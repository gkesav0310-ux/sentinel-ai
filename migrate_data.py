
import sqlite3

from agent.memory import get_connection as get_memory_connection
from agent.order_tools import get_connection as get_order_connection


def migrate_customer_history():

    source = sqlite3.connect("sentinel_memory.db")
    source.row_factory = sqlite3.Row

    records = source.execute("""
        SELECT *
        FROM customer_history
        ORDER BY id
    """).fetchall()

    with get_memory_connection() as destination:
        with destination.cursor() as cursor:

            for record in records:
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
                    DO NOTHING
                """, (
                    record["interaction_id"],
                    record["order_id"],
                    record["customer_name"],
                    record["complaint"],
                    record["category"],
                    record["human_decision"],
                    record["created_at"]
                ))

    source.close()

    print(f"[MIGRATION] Customer history processed: {len(records)} records.")


def migrate_orders():

    source = sqlite3.connect("orders.db")
    source.row_factory = sqlite3.Row

    records = source.execute("""
        SELECT *
        FROM orders
    """).fetchall()

    with get_order_connection() as destination:
        with destination.cursor() as cursor:

            for record in records:
                cursor.execute("""
                    INSERT INTO orders (
                        order_id,
                        customer_name,
                        product,
                        order_status,
                        expected_delivery
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (order_id)
                    DO NOTHING
                """, (
                    record["order_id"],
                    record["customer_name"],
                    record["product"],
                    record["order_status"],
                    record["expected_delivery"]
                ))

    source.close()

    print(f"[MIGRATION] Orders processed: {len(records)} records.")


if __name__ == "__main__":

    print("=" * 50)
    print("       SENTINEL AI DATA MIGRATION")
    print("=" * 50)

    migrate_customer_history()
    migrate_orders()

    print("\n[MIGRATION] Migration process completed.")
