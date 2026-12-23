
from psycopg.errors import UniqueViolation

from commerce.db import get_connection
from commerce.auth import normalize_mobile


def get_customer_profile(customer_id):
    """Retrieve an active customer's profile."""

    with get_connection() as conn:
        customer = conn.execute(
            """
            SELECT
                id,
                full_name,
                email,
                mobile,
                created_at
            FROM customers
            WHERE id = %s
              AND is_active = TRUE
            """,
            (customer_id,)
        ).fetchone()

    return customer


def update_customer_profile(customer_id, full_name, mobile):
    """Update the authenticated customer's name and mobile."""

    full_name = full_name.strip()

    if len(full_name) < 2:
        raise ValueError("Enter a valid full name.")

    mobile = normalize_mobile(mobile)

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE customers
                    SET full_name = %s,
                        mobile = %s,
                        updated_at = NOW()
                    WHERE id = %s
                      AND is_active = TRUE
                    RETURNING id, full_name, email, mobile
                    """,
                    (full_name, mobile, customer_id)
                )

                customer = cur.fetchone()

        if not customer:
            raise ValueError("Customer account not found.")

        return customer

    except UniqueViolation as exc:
        raise ValueError(
            "This mobile number is already registered."
        ) from exc


def get_customer_purchase_history(customer_id):
    """Return purchase history belonging to this customer."""

    with get_connection() as conn:
        orders = conn.execute(
            """
            SELECT
                o.id,
                o.order_number,
                o.status,
                o.subtotal_aed,
                o.shipping_aed,
                o.total_aed,
                o.payment_status,
                o.expected_delivery,
                o.created_at,
                COUNT(oi.id) AS total_items
            FROM customer_orders o
            LEFT JOIN order_items oi
                ON oi.order_id = o.id
            WHERE o.customer_id = %s
            GROUP BY o.id
            ORDER BY o.created_at DESC
            """,
            (customer_id,)
        ).fetchall()

    return orders


def track_customer_order(customer_id, order_number):
    """
    Track an order only when it belongs to this customer.
    """

    order_number = order_number.strip()

    with get_connection() as conn:

        order = conn.execute(
            """
            SELECT
                id,
                order_number,
                status,
                payment_status,
                subtotal_aed,
                shipping_aed,
                total_aed,
                shipping_address,
                expected_delivery,
                created_at,
                updated_at
            FROM customer_orders
            WHERE customer_id = %s
              AND order_number = %s
            """,
            (customer_id, order_number)
        ).fetchone()

        if not order:
            return None

        items = conn.execute(
            """
            SELECT
                product_name,
                quantity,
                unit_price_aed,
                line_total_aed
            FROM order_items
            WHERE order_id = %s
            ORDER BY id
            """,
            (order["id"],)
        ).fetchall()

        events = conn.execute(
            """
            SELECT
                status,
                note,
                created_at
            FROM order_events
            WHERE order_id = %s
            ORDER BY created_at ASC, id ASC
            """,
            (order["id"],)
        ).fetchall()

    return {
        "order": order,
        "items": items,
        "events": events
    }
