
from psycopg.types.json import Jsonb

from commerce.db import get_connection


ALLOWED_ROLES = ("ADMIN", "SUPPORT_AGENT", "ORDER_MANAGER")

ALLOWED_STATUSES = (
    "CONFIRMED",
    "PROCESSING",
    "SHIPPED",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
    "CANCELLED"
)


def _verify_staff(cur, staff_id, allowed_roles=None):
    cur.execute(
        """
        SELECT id, full_name, role
        FROM staff_users
        WHERE id = %s AND is_active = TRUE
        """,
        (staff_id,)
    )

    staff = cur.fetchone()

    if not staff:
        raise PermissionError("Active staff account required.")

    roles = allowed_roles or ALLOWED_ROLES

    if staff["role"] not in roles:
        raise PermissionError("You are not authorized for this action.")

    return staff


def get_all_orders(staff_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    o.id,
                    o.order_number,
                    o.customer_id,
                    c.full_name AS customer_name,
                    c.email AS customer_email,
                    o.status,
                    o.payment_status,
                    o.subtotal_aed,
                    o.shipping_aed,
                    o.total_aed,
                    o.expected_delivery,
                    o.created_at
                FROM customer_orders o
                JOIN customers c ON c.id = o.customer_id
                ORDER BY o.created_at DESC
                """
            )

            return cur.fetchall()


def search_order(staff_id, order_number):
    order_number = order_number.strip()

    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    o.id,
                    o.order_number,
                    o.customer_id,
                    c.full_name AS customer_name,
                    c.email AS customer_email,
                    o.status,
                    o.payment_status,
                    o.total_aed,
                    o.shipping_address,
                    o.expected_delivery,
                    o.created_at
                FROM customer_orders o
                JOIN customers c ON c.id = o.customer_id
                WHERE o.order_number = %s
                """,
                (order_number,)
            )

            order = cur.fetchone()

            if not order:
                return None

            cur.execute(
                """
                SELECT product_name, quantity,
                       unit_price_aed, line_total_aed
                FROM order_items
                WHERE order_id = %s
                ORDER BY id
                """,
                (order["id"],)
            )

            items = cur.fetchall()

            cur.execute(
                """
                SELECT status, note, created_at
                FROM order_events
                WHERE order_id = %s
                ORDER BY created_at, id
                """,
                (order["id"],)
            )

            events = cur.fetchall()

    return {
        "order": order,
        "items": items,
        "events": events
    }


def update_order_status(
    staff_id,
    order_number,
    new_status,
    note=""
):
    order_number = order_number.strip()
    new_status = new_status.strip().upper()
    note = note.strip()

    if new_status not in ALLOWED_STATUSES:
        raise ValueError("Invalid order status.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            staff = _verify_staff(
                cur,
                staff_id,
                allowed_roles=("ADMIN", "ORDER_MANAGER")
            )

            cur.execute(
                """
                SELECT id, status
                FROM customer_orders
                WHERE order_number = %s
                FOR UPDATE
                """,
                (order_number,)
            )

            order = cur.fetchone()

            if not order:
                raise ValueError("Order not found.")

            old_status = order["status"]

            if old_status == new_status:
                raise ValueError("Order already has this status.")

            if old_status in ("CANCELLED", "DELIVERED"):
                raise ValueError(
                    "This order cannot be updated from its current status."
                )

            if old_status == "REFUNDED":
                raise ValueError("Refunded orders cannot be updated.")

            cur.execute(
                """
                UPDATE customer_orders
                SET status = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (new_status, order["id"])
            )

            event_note = (
                note or f"Status changed from {old_status} to {new_status}."
            )

            cur.execute(
                """
                INSERT INTO order_events (
                    order_id,
                    status,
                    note,
                    updated_by
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    order["id"],
                    new_status,
                    event_note,
                    staff_id
                )
            )

            cur.execute(
                """
                INSERT INTO audit_logs (
                    actor_type,
                    actor_id,
                    action,
                    entity_type,
                    entity_id,
                    details
                )
                VALUES (
                    'STAFF',
                    %s,
                    'ORDER_STATUS_UPDATED',
                    'ORDER',
                    %s,
                    %s
                )
                """,
                (
                    staff_id,
                    order["id"],
                    Jsonb({
                        "order_number": order_number,
                        "old_status": old_status,
                        "new_status": new_status,
                        "note": event_note,
                        "staff_name": staff["full_name"]
                    })
                )
            )

    return {
        "order_number": order_number,
        "old_status": old_status,
        "new_status": new_status,
        "updated_by": staff["full_name"]
    }
