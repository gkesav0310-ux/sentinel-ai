
from psycopg.types.json import Jsonb

from commerce.db import get_connection


def _verify_staff(cur, staff_id):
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

    if staff["role"] not in ("ADMIN", "SUPPORT_AGENT"):
        raise PermissionError(
            "You are not authorized to review refunds."
        )

    return staff


def get_pending_refunds(staff_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    r.id AS refund_id,
                    r.order_id,
                    o.order_number,
                    r.customer_id,
                    c.full_name AS customer_name,
                    c.email AS customer_email,
                    r.reason,
                    r.amount_aed,
                    r.status,
                    r.requested_at
                FROM refund_requests r
                JOIN customer_orders o ON o.id = r.order_id
                JOIN customers c ON c.id = r.customer_id
                WHERE r.status = 'PENDING'
                ORDER BY r.requested_at ASC
                """
            )

            return cur.fetchall()


def review_refund(
    staff_id,
    refund_id,
    decision,
    reviewer_notes=""
):
    decision = decision.strip().upper()
    reviewer_notes = reviewer_notes.strip()

    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("Decision must be APPROVED or REJECTED.")

    if len(reviewer_notes) < 5:
        raise ValueError("Please provide review notes.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            staff = _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT id, order_id, customer_id, amount_aed, status
                FROM refund_requests
                WHERE id = %s
                FOR UPDATE
                """,
                (refund_id,)
            )

            refund = cur.fetchone()

            if not refund:
                raise ValueError("Refund request not found.")

            if refund["status"] != "PENDING":
                raise ValueError(
                    "This refund request has already been reviewed."
                )

            cur.execute(
                """
                UPDATE refund_requests
                SET status = %s,
                    reviewed_by = %s,
                    reviewer_notes = %s,
                    reviewed_at = NOW()
                WHERE id = %s
                """,
                (
                    decision,
                    staff_id,
                    reviewer_notes,
                    refund_id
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
                    'REFUND_REVIEWED',
                    'REFUND',
                    %s,
                    %s
                )
                """,
                (
                    staff_id,
                    refund_id,
                    Jsonb({
                        "decision": decision,
                        "amount_aed": str(refund["amount_aed"]),
                        "customer_id": refund["customer_id"],
                        "staff_name": staff["full_name"],
                        "reviewer_notes": reviewer_notes
                    })
                )
            )

    return {
        "refund_id": refund_id,
        "decision": decision,
        "reviewed_by": staff["full_name"]
    }


def get_refund_details(staff_id, refund_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    r.id AS refund_id,
                    r.order_id,
                    o.order_number,
                    r.customer_id,
                    c.full_name AS customer_name,
                    c.email AS customer_email,
                    r.reason,
                    r.amount_aed,
                    r.status,
                    r.reviewed_by,
                    r.reviewer_notes,
                    r.requested_at,
                    r.reviewed_at
                FROM refund_requests r
                JOIN customer_orders o ON o.id = r.order_id
                JOIN customers c ON c.id = r.customer_id
                WHERE r.id = %s
                """,
                (refund_id,)
            )

            return cur.fetchone()
