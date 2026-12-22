
from langgraph.types import Command

from agent.graph import sentinel_graph
from agent.memory import initialize_memory, save_interaction


def start_interaction(complaint, interaction_id):
    """Start a new Sentinel customer-support workflow."""

    initialize_memory()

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

    result = sentinel_graph.invoke(initial_state, config=config)

    if "__interrupt__" in result:
        interrupt_data = result["__interrupt__"][0].value

        return {
            "awaiting_approval": True,
            "interrupt_data": interrupt_data,
            "result": result
        }

    save_completed_interaction(complaint, interaction_id, result)

    return {
        "awaiting_approval": False,
        "interrupt_data": None,
        "result": result
    }


def resume_interaction(decision, complaint, interaction_id):
    """Resume Sentinel after a human approval decision."""

    config = {
        "configurable": {
            "thread_id": interaction_id
        }
    }

    result = sentinel_graph.invoke(
        Command(resume=decision),
        config=config
    )

    save_completed_interaction(complaint, interaction_id, result)

    return result


def save_completed_interaction(complaint, interaction_id, result):
    """Save a completed interaction to persistent customer memory."""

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
