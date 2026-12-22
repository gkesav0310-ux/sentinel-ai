
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing from environment variables.")

    return psycopg.connect(DATABASE_URL)


def initialize_database():
    """Create the PostgreSQL orders table and insert sample orders."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    customer_name TEXT,
                    product TEXT,
                    order_status TEXT,
                    expected_delivery TEXT
                )
            """)

            sample_orders = [
                ("ORD-1001", "Alex", "Laptop", "Delayed", "2026-12-18"),
                ("ORD-1002", "Sarah", "Headphones", "Shipped", "2026-12-23"),
                ("ORD-1003", "John", "Smartphone", "Delivered", "2026-12-19"),
                ("ORD-1004", "Emma", "Keyboard", "Processing", "2026-12-25")
            ]

            cursor.executemany("""
                INSERT INTO orders (
                    order_id,
                    customer_name,
                    product,
                    order_status,
                    expected_delivery
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (order_id) DO NOTHING
            """, sample_orders)

    print("[DATABASE] PostgreSQL orders database initialized.")


def lookup_order(order_id: str):
    """Retrieve an order using its order ID."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT order_id, customer_name, product,
                       order_status, expected_delivery
                FROM orders
                WHERE order_id = %s
            """, (order_id,))

            order = cursor.fetchone()

    if order is None:
        return {
            "found": False,
            "message": f"No order found with ID {order_id}"
        }

    return {
        "found": True,
        "order": {
            "order_id": order[0],
            "customer_name": order[1],
            "product": order[2],
            "order_status": order[3],
            "expected_delivery": order[4]
        }
    }


# Initialize the database when this module is imported
initialize_database()
