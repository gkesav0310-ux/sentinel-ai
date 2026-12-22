
import sqlite3
from datetime import datetime

DATABASE = "sentinel_memory.db"


def initialize_memory():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interaction_id TEXT,
            order_id TEXT,
            customer_name TEXT,
            complaint TEXT,
            category TEXT,
            human_decision TEXT,
            created_at TEXT
        )
    """)

    # Migrate existing databases without deleting old records
    cursor.execute("PRAGMA table_info(customer_history)")
    columns = [column[1] for column in cursor.fetchall()]

    if "interaction_id" not in columns:
        cursor.execute("""
            ALTER TABLE customer_history
            ADD COLUMN interaction_id TEXT
        """)

    # Prevent the same interaction ID from being stored twice
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_customer_history_interaction_id
        ON customer_history(interaction_id)
        WHERE interaction_id IS NOT NULL
    """)

    connection.commit()
    connection.close()

    print("[MEMORY] Customer memory database initialized.")



def save_interaction(
    interaction_id,
    order_id,
    customer_name,
    complaint,
    category,
    human_decision
):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # Update an existing interaction if it was previously saved
    cursor.execute("""
        UPDATE customer_history
        SET order_id = ?,
            customer_name = ?,
            complaint = ?,
            category = ?,
            human_decision = ?,
            created_at = ?
        WHERE interaction_id = ?
    """, (
        order_id,
        customer_name,
        complaint,
        category,
        human_decision,
        datetime.now().isoformat(),
        interaction_id
    ))

    # Insert only if this interaction is new
    if cursor.rowcount == 0:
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
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            interaction_id,
            order_id,
            customer_name,
            complaint,
            category,
            human_decision,
            datetime.now().isoformat()
        ))

        print("[MEMORY] Customer interaction saved.")
    else:
        print("[MEMORY] Customer interaction updated.")

    connection.commit()
    connection.close()



def get_customer_history(order_id):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT order_id, customer_name, complaint,
       category, human_decision, created_at, interaction_id
        FROM customer_history
        WHERE order_id = ?
        ORDER BY id DESC
    """, (order_id,))

    history = cursor.fetchall()

    connection.close()

    return history


def get_all_interactions():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT interaction_id, order_id, customer_name,
               complaint, category, human_decision, created_at
        FROM customer_history
        ORDER BY id DESC
    """)

    interactions = cursor.fetchall()

    connection.close()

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
