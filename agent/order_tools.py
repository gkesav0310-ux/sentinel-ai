
import sqlite3
from pathlib import Path

# Store the database in the main project folder
DATABASE_PATH = Path(__file__).parent.parent / "orders.db"


def initialize_database():
    """Create the orders table and insert sample orders."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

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
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?, ?)
    """, sample_orders)

    connection.commit()
    connection.close()


def lookup_order(order_id: str):
    """Retrieve an order using its order ID."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM orders WHERE order_id = ?",
        (order_id,)
    )

    order = cursor.fetchone()
    connection.close()

    if order is None:
        return {
            "found": False,
            "message": f"No order found with ID {order_id}"
        }

    return {
        "found": True,
        "order": dict(order)
    }


# Initialize the database when this module is imported
initialize_database()
