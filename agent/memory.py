
import os
from datetime import datetime

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing from environment variables.")

    return psycopg.connect(DATABASE_URL)


def initialize_memory():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS customer_history (
                    id BIGSERIAL PRIMARY KEY,
                    interaction_id TEXT,
                    order_id TEXT,
                    customer_name TEXT,
                    complaint TEXT,
                    category TEXT,
                    human_decision TEXT,
                    created_at TEXT
                )
            """)

            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                idx_customer_history_interaction_id
                ON customer_history(interaction_id)
                WHERE interaction_id IS NOT NULL
            """)

    print("[MEMORY] PostgreSQL customer memory initialized.")


def save_interaction(
    interaction_id,
    order_id,
    customer_name,
    complaint,
    category,
    human_decision
):

    created_at = datetime.now().isoformat()

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO customer_history (
                    interaction_id,
                    order_id,
                    customer_name,
                    complaint,
                    category,
                    human_decision,
                    created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)

                ON CONFLICT (interaction_id)
                WHERE interaction_id IS NOT NULL
                DO UPDATE SET
                    order_id = EXCLUDED.order_id,
                    customer_name = EXCLUDED.customer_name,
                    complaint = EXCLUDED.complaint,
                    category = EXCLUDED.category,
                    human_decision = EXCLUDED.human_decision,
                    created_at = EXCLUDED.created_at
            """, (
                interaction_id,
                order_id,
                customer_name,
                complaint,
                category,
                human_decision,
                created_at
            ))

    print("[MEMORY] Customer interaction saved or updated.")


def get_customer_history(order_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT order_id, customer_name, complaint,
                       category, human_decision, created_at,
                       interaction_id
                FROM customer_history
                WHERE order_id = %s
                ORDER BY id DESC
            """, (order_id,))

            history = cursor.fetchall()

    return history


def get_all_interactions():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT interaction_id, order_id, customer_name,
                       complaint, category, human_decision, created_at
                FROM customer_history
                ORDER BY id DESC
            """)

            interactions = cursor.fetchall()

    return interactions


def analyze_customer_risk(order_id):

    history = get_customer_history(order_id)

    total_complaints = len(history)

    refund_requests = sum(
        1 for item in history
        if str(item[3]).upper() == "REFUND_REQUEST"
    )

    rejected_refunds = sum(
        1 for item in history
        if (
            str(item[3]).upper() == "REFUND_REQUEST"
            and str(item[4]).upper() == "REJECT"
        )
    )

    risk_score = 0
    risk_factors = []

    # Repeated complaints
    if total_complaints >= 3:
        risk_score += 30
        risk_factors.append("Three or more recorded interactions")

    elif total_complaints == 2:
        risk_score += 15
        risk_factors.append("Repeated interaction history")

    # Multiple refund requests
    if refund_requests >= 3:
        risk_score += 30
        risk_factors.append("Three or more refund requests")

    elif refund_requests == 2:
        risk_score += 20
        risk_factors.append("Multiple refund requests")

    # Previous rejected refund decisions
    if rejected_refunds >= 2:
        risk_score += 25
        risk_factors.append("Multiple previously rejected refund requests")

    elif rejected_refunds == 1:
        risk_score += 10
        risk_factors.append("One previously rejected refund request")

    risk_score = min(risk_score, 100)

    if risk_score >= 50:
        risk_level = "HIGH"

    elif risk_score >= 20:
        risk_level = "MEDIUM"

    else:
        risk_level = "LOW"

    return {
        "order_id": order_id,
        "total_interactions": total_complaints,
        "refund_requests": refund_requests,
        "rejected_refunds": rejected_refunds,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "risk_factors": risk_factors
    }
