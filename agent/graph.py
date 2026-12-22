import os
import re
import atexit

from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langchain_groq import ChatGroq

from agent.state import SentinelState
from agent.order_tools import lookup_order
from agent.memory import get_customer_history

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"

llm = ChatGroq(
    model=MODEL_NAME,
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


def extract_order_id(state: SentinelState):
    """Extract an order ID from the complaint."""

    print("\n[SENTINEL] Looking for order ID...")

    complaint = state["complaint"]

    match = re.search(
        r"\bORD-\d+\b",
        complaint,
        re.IGNORECASE
    )

    if not match:
        print("[SENTINEL] No order ID found.")

        return {
            "order_id": "",
            "order_details": {
                "found": False,
                "message": "Customer did not provide an order ID."
            }
        }

    order_id = match.group(0).upper()

    print(f"[SENTINEL] Order ID identified: {order_id}")

    return {
        "order_id": order_id
    }


def retrieve_order(state: SentinelState):
    """Retrieve the order from the local database."""

    print("\n[SENTINEL] Retrieving order information...")

    order_id = state.get("order_id", "")

    if not order_id:
        return {
            "order_details": {
                "found": False,
                "message": "Order lookup skipped because no order ID was provided."
            }
        }

    result = lookup_order(order_id)

    print("[SENTINEL] Database lookup completed.")

    return {
        "order_details": result
    }


def retrieve_customer_history(state: SentinelState):

    print("\n[SENTINEL] Checking previous customer interactions...")

    order_id = state.get("order_id", "")

    history = get_customer_history(order_id) if order_id else []

    print(f"[SENTINEL] Found {len(history)} previous interaction(s).")

    return {
        "customer_history": history
    }

def classify_complaint(state: SentinelState):
    """Identify the category of the customer complaint."""

    print("\n[SENTINEL] Classifying customer complaint...")

    prompt = f"""
    Classify this customer support complaint into exactly ONE category.

    Available categories:
    DELIVERY_ISSUE
    REFUND_REQUEST
    DAMAGED_PRODUCT
    CANCELLATION
    GENERAL_QUERY

    CUSTOMER COMPLAINT:
    {state['complaint']}

    Return ONLY the category name.
    Do not explain your answer.
    """

    response = llm.invoke(prompt)

    category = response.content.strip().upper()

    allowed_categories = {
        "DELIVERY_ISSUE",
        "REFUND_REQUEST",
        "DAMAGED_PRODUCT",
        "CANCELLATION",
        "GENERAL_QUERY"
    }

    if category not in allowed_categories:
        category = "GENERAL_QUERY"

    print(f"[SENTINEL] Complaint category: {category}")

    return {
        "category": category
    }


def investigate_delivery(state: SentinelState):
    """Investigate a delayed or missing delivery."""

    print("\n[SENTINEL] Starting delivery investigation...")

    order_details = state.get("order_details", {})

    if not order_details.get("found"):
        return {
            "delivery_report": "Investigation could not proceed: order not found."
        }

    order = order_details["order"]

    report = f"""
    DELIVERY INVESTIGATION REPORT

    Order ID: {order['order_id']}
    Customer: {order['customer_name']}
    Product: {order['product']}
    Current Status: {order['order_status']}
    Expected Delivery: {order['expected_delivery']}

    Investigation Result:
    The order is currently marked as {order['order_status']}.
    Human support should investigate the delivery delay
    and contact the customer with an update.

    Refund Decision: Pending human review.
    """

    print("[SENTINEL] Delivery investigation completed.")

    return {
        "delivery_report": report
    }







def analyze_complaint(state: SentinelState):
    """Analyze the complaint using current order data and customer history."""

    print("\n[SENTINEL] Analyzing customer complaint...")

    history = state.get("customer_history", [])
    order_id = state.get("order_id", "")
    current_decision = state.get("human_decision", "PENDING")

    print(f"[SENTINEL] Found {len(history)} previous interaction(s).")

    # Python determines repeat complaint status.
    repeat_complaint = len(history) > 0

    repeat_status = (
        "YES - Previous interaction exists for this order."
        if repeat_complaint
        else "NO - No previous interaction exists for this order."
    )

    # Generate historical interaction report directly from database.
    # No AI-generated historical decisions.

    history_report = []

    for index, record in enumerate(history, start=1):

        previous_order = record[0]
        customer_name = record[1]
        previous_complaint = record[2]
        previous_category = record[3]
        previous_decision = record[4]
        previous_date = record[5]

        history_report.append(
            f"""
Interaction {index}:
    Order ID: {previous_order}
    Customer: {customer_name}
    Complaint: {previous_complaint}
    Category: {previous_category}
    Human Decision: {previous_decision}
    Date: {previous_date}
"""
        )

    if history_report:
        historical_section = "\n".join(history_report)
    else:
        historical_section = "No previous interactions found."

    prompt = f"""
You are Sentinel AI, a customer support analysis assistant.

CURRENT CUSTOMER COMPLAINT:
{state['complaint']}

CURRENT ORDER ID:
{order_id}

CURRENT ORDER DATABASE RESULT:
{state.get('order_details', {})}

SYSTEM-DETECTED REPEAT COMPLAINT STATUS:
{repeat_status}

Analyze the complaint and identify:

1. Main problem
2. Customer's intent
3. Urgency (Low, Medium, High)
4. Whether this is a repeat complaint

RULES:

- The system-detected repeat complaint status is authoritative.
- Do not invent previous customer interactions.
- Do not discuss historical human decisions.
- Do not approve or reject refunds.
- Do not claim that a refund has been processed.
- Do not promise a refund.
- Do not invent refund timelines or follow-up deadlines.
- Do not invent company policies.
- Use database information as the source of truth.
- If information is unavailable, explicitly state that.

Do not generate a recommended refund action.
Do not generate a customer-facing refund promise.

Present the analysis in a structured format.
"""

    response = llm.invoke(prompt)
    analysis = response.content.strip()

    # SYSTEM-CONTROLLED DECISION INTEGRITY LAYER

    if current_decision == "APPROVE":
        verified_decision = "APPROVED by the human reviewer."

    elif current_decision == "REJECT":
        verified_decision = "REJECTED by the human reviewer."

    else:
        verified_decision = "PENDING human review."

    # Deterministic historical report generated by Python.

    historical_decision_report = f"""

==================================================
HISTORICAL CUSTOMER INTERACTION REPORT
==================================================

Order ID: {order_id}

Total Previous Interactions: {len(history)}

{historical_section}

IMPORTANT:
- These decisions are historical records only.
- They do not determine the current human decision.
- Every interaction above is retrieved from the database.

==================================================
"""

    decision_integrity_report = f"""

==================================================
SYSTEM-VERIFIED OPERATIONAL REPORT
==================================================

Order ID: {order_id}

Current Human Decision: {current_decision}

Verified Decision:
{verified_decision}

Refund Processing Status:
NOT PROCESSED BY SENTINEL AI.

Operational Restrictions:
- Sentinel AI does not process refunds.
- Approval does not mean payment has been issued.
- No refund timeline has been established.
- Previous decisions do not determine the current decision.
- Only authorized human or external business systems
  can initiate actual refund processing.

Repeat Complaint Status:
{repeat_status}

==================================================
"""

    final_analysis = (
        analysis
        + "\n\n"
        + historical_decision_report
        + "\n"
        + decision_integrity_report
    )

    return {
        "analysis": final_analysis,
        "status": "analyzed"
    }


def route_complaint(state: SentinelState):
    """Choose the next workflow node based on complaint category."""

    category = state.get("category", "GENERAL_QUERY")

    print(f"\n[SENTINEL] Routing complaint: {category}")

    if category == "DELIVERY_ISSUE":
        return "investigate_delivery"

    if category == "REFUND_REQUEST":
        return "prepare_refund_review"

    return "analyze_complaint"


def prepare_refund_review(state: SentinelState):
    """Prepare a refund recommendation for human approval."""

    print("\n[SENTINEL] Preparing refund review...")

    order_details = state.get("order_details", {})

    if not order_details.get("found"):
        recommendation = (
            "Refund review cannot proceed because the order "
            "could not be found. Human investigation required."
        )

    else:
        order = order_details["order"]

        recommendation = f"""
        REFUND REVIEW REQUEST

        Order ID: {order['order_id']}
        Customer: {order['customer_name']}
        Product: {order['product']}
        Order Status: {order['order_status']}

        Customer Request: Refund

        Sentinel Recommendation:
        Review this refund request because the order is
        currently marked as {order['order_status']}.

        No refund has been processed.
        Human approval is required.
        """

    print("[SENTINEL] Refund recommendation prepared.")

    return {
        "refund_recommendation": recommendation,
        "human_decision": "PENDING"
    }


def request_human_approval(state: SentinelState):
    """Pause Sentinel and request human approval."""

    print("\n[SENTINEL] Waiting for human approval...")

    decision = interrupt({
        "message": "Human approval required before proceeding.",
        "refund_recommendation": state["refund_recommendation"]
    })

    decision = str(decision).strip().upper()

    if decision not in {"APPROVE", "REJECT"}:
        decision = "INVALID"

    print(f"[SENTINEL] Human decision received: {decision}")

    return {
        "human_decision": decision
    }




def route_after_delivery(state: SentinelState):
    """Check whether the customer also requested a refund."""

    complaint = state["complaint"].lower()

    refund_keywords = ["refund", "money back", "reimburse"]

    if any(word in complaint for word in refund_keywords):
        return "prepare_refund_review"

    return "analyze_complaint"



def build_sentinel_graph():

    workflow = StateGraph(SentinelState)

    # Register all nodes
    workflow.add_node("extract_order_id", extract_order_id)
    workflow.add_node("retrieve_order", retrieve_order)
    workflow.add_node("retrieve_customer_history", retrieve_customer_history)
    workflow.add_node("classify_complaint", classify_complaint)
    workflow.add_node("investigate_delivery", investigate_delivery)
    workflow.add_node("prepare_refund_review", prepare_refund_review)
    workflow.add_node("request_human_approval", request_human_approval)
    workflow.add_node("analyze_complaint", analyze_complaint)

    # Main workflow
    workflow.add_edge(START, "extract_order_id")
    workflow.add_edge("extract_order_id", "retrieve_order")
    workflow.add_edge("retrieve_order", "retrieve_customer_history")
    workflow.add_edge("retrieve_customer_history", "classify_complaint")


    # Complaint classification routing
    workflow.add_conditional_edges(
        "classify_complaint",
        route_complaint,
        {
            "investigate_delivery": "investigate_delivery",
            "prepare_refund_review": "prepare_refund_review",
            "analyze_complaint": "analyze_complaint"
        }
    )

    # Delivery investigation routing
    workflow.add_conditional_edges(
        "investigate_delivery",
        route_after_delivery,
        {
            "prepare_refund_review": "prepare_refund_review",
            "analyze_complaint": "analyze_complaint"
        }
    )


    # Human approval workflow
    workflow.add_edge("prepare_refund_review", "request_human_approval")
    workflow.add_edge("request_human_approval", "analyze_complaint")
    workflow.add_edge("analyze_complaint", END)

    # Persistent PostgreSQL checkpoint storage
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is missing from environment variables.")

    connection_pool = ConnectionPool(
        conninfo=database_url,
        max_size=5,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row
        },
        open=True
    )
    atexit.register(connection_pool.close)

    checkpointer = PostgresSaver(connection_pool)
    checkpointer.setup()

    return workflow.compile(checkpointer=checkpointer)


sentinel_graph = build_sentinel_graph()

