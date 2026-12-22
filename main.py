
from langgraph.types import Command
import uuid
from agent.graph import sentinel_graph
from agent.order_tools import lookup_order

from agent.memory import (
    initialize_memory,
    save_interaction,
    get_customer_history
)


def main():
    initialize_memory()
    interaction_id = str(uuid.uuid4())

    print(f"\n[SENTINEL] Interaction ID: {interaction_id}")

    print("\n" + "=" * 60)
    print("                 SENTINEL AI")
    print("          CUSTOMER SUPPORT AGENT")
    print("=" * 60)

    complaint = """
My order ORD-1001 was supposed to arrive three days ago.
I have contacted support twice and nobody has
responded. I want a refund.
"""

    print("\n[NEW CUSTOMER COMPLAINT]")
    print(complaint)

    initial_state = {
        "complaint": complaint,
        "analysis": "",
        "status": "pending",
        "order_id": "",
        "order_details": {},
        "category": "",
        "delivery_report": "",
        "refund_recommendation": "",
        "human_decision": "PENDING",
        "customer_history": []
    }

    config = {
        "configurable": {
            "thread_id": interaction_id
        }
    }

    print("\n[SYSTEM] Starting Sentinel workflow...")

    result = sentinel_graph.invoke(initial_state, config=config)

    print("\n" + "=" * 60)
    print("             SENTINEL AI ANALYSIS")
    print("=" * 60)

    print("\nCOMPLAINT CATEGORY:")
    print(result.get("category", "Not classified"))

    print("\nDELIVERY INVESTIGATION:")
    print(result.get("delivery_report", "No delivery investigation performed."))

    if "__interrupt__" in result:

        interrupt_data = result["__interrupt__"][0].value

        print("\n" + "=" * 60)
        print("             HUMAN APPROVAL REQUIRED")
        print("=" * 60)

        print("\n", interrupt_data.get("message", "Approval required."))

        print("\nREFUND RECOMMENDATION:")
        print(interrupt_data.get("refund_recommendation", "Not available."))

        while True:
            decision = input(
                "\nEnter your decision (APPROVE / REJECT): "
            ).strip().upper()

            if decision in ["APPROVE", "REJECT"]:
                break

            print("Invalid decision. Please enter APPROVE or REJECT.")

        print("\n[SYSTEM] Resuming Sentinel workflow...")

        result = sentinel_graph.invoke(
            Command(resume=decision),
            config=config
        )

    print("\n" + "=" * 60)
    print("             FINAL SENTINEL REPORT")
    print("=" * 60)

    print("\nSTATUS:", result.get("status", "Completed"))

    print("\nHUMAN DECISION:")
    print(result.get("human_decision", "Not required"))

    print("\nANALYSIS:")
    print(result.get("analysis", "No analysis generated."))
    
    # Save completed customer interaction to persistent memory
    order_details = result.get("order_details", {})
    order = order_details.get("order", {})
    customer_name = order.get("customer_name", "Unknown")


    save_interaction(
        interaction_id=interaction_id,
        order_id=result.get("order_id", ""),
        customer_name=customer_name,
        complaint=complaint.strip(),
        category=result.get("category", "UNKNOWN"),
        human_decision=result.get("human_decision", "NOT_REQUIRED")
    )



    print("\n[SYSTEM] Workflow completed.")
    print("\nNote: This demo records approval only. It does not issue an actual refund.")


if __name__ == "__main__":
    main()
