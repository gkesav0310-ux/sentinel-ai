
from psycopg.types.json import Jsonb

from commerce.db import get_connection


def create_refund_request(customer_id, order_number, reason):
    order_number = order_number.strip()
    reason = reason.strip()

    if len(reason) < 5:
        raise ValueError("Please provide a valid refund reason.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id, total_aed, status
                FROM customer_orders
                WHERE customer_id = %s
                  AND order_number = %s
                FOR UPDATE
                """,
                (customer_id, order_number)
            )

            order = cur.fetchone()

            if not order:
                raise ValueError("Order not found.")

            if order["status"] in ("CANCELLED", "REFUNDED"):
                raise ValueError(
                    "A refund request cannot be submitted for this order."
                )

            cur.execute(
                """
                SELECT id
                FROM refund_requests
                WHERE order_id = %s
                  AND status IN ('PENDING', 'APPROVED')
                """,
                (order["id"],)
            )

            if cur.fetchone():
                raise ValueError(
                    "An active refund request already exists."
                )

            cur.execute(
                """
                INSERT INTO refund_requests (
                    order_id,
                    customer_id,
                    reason,
                    amount_aed,
                    status
                )
                VALUES (%s, %s, %s, %s, 'PENDING')
                RETURNING id, order_id, customer_id,
                          reason, amount_aed, status,
                          requested_at
                """,
                (
                    order["id"],
                    customer_id,
                    reason,
                    order["total_aed"]
                )
            )

            refund = cur.fetchone()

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
                    'CUSTOMER',
                    %s,
                    'REFUND_REQUESTED',
                    'REFUND',
                    %s,
                    %s
                )
                """,
                (
                    customer_id,
                    refund["id"],
                    Jsonb({
                        "order_number": order_number,
                        "reason": reason
                    })
                )
            )

    return refund


def get_customer_refund_requests(customer_id):
    with get_connection() as conn:
        refunds = conn.execute(
            """
            SELECT
                r.id,
                o.order_number,
                r.reason,
                r.amount_aed,
                r.status,
                r.requested_at,
                r.reviewed_at,
                r.reviewer_notes
            FROM refund_requests r
            JOIN customer_orders o ON o.id = r.order_id
            WHERE r.customer_id = %s
            ORDER BY r.requested_at DESC
            """,
            (customer_id,)
        ).fetchall()

    return refunds
