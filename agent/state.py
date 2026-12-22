
from typing import TypedDict


class SentinelState(TypedDict):
    complaint: str
    analysis: str
    status: str
    order_id: str
    order_details: dict
    category: str
    delivery_report: str
    refund_recommendation: str
    human_decision: str
    customer_history: list
