
from commerce.db import get_connection


ALLOWED_ROLES = ("ADMIN", "SUPPORT_AGENT", "ORDER_MANAGER")


def _verify_staff(cur, staff_id):
    cur.execute(
        """
        SELECT id, role
        FROM staff_users
        WHERE id = %s AND is_active = TRUE
        """,
        (staff_id,)
    )

    staff = cur.fetchone()

    if not staff:
        raise PermissionError("Active staff account required.")

    if staff["role"] not in ALLOWED_ROLES:
        raise PermissionError("Unauthorized analytics access.")

    return staff


def get_dashboard_analytics(staff_id):
    with get_connection() as conn:
        with conn.cursor() as cur:

            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM customers
                     WHERE is_active = TRUE) AS total_customers,

                    (SELECT COUNT(*) FROM staff_users
                     WHERE is_active = TRUE) AS total_staff,

                    (SELECT COUNT(*) FROM customer_orders)
                    AS total_orders,

                    (SELECT COALESCE(SUM(total_aed), 0)
                     FROM customer_orders
                     WHERE payment_status = 'PAID')
                    AS total_revenue_aed,

                    (SELECT COUNT(*) FROM customer_orders
                     WHERE status IN ('PLACED', 'CONFIRMED',
                                      'PROCESSING', 'SHIPPED',
                                      'OUT_FOR_DELIVERY'))
                    AS active_orders,

                    (SELECT COUNT(*) FROM customer_orders
                     WHERE status = 'DELIVERED')
                    AS delivered_orders,

                    (SELECT COUNT(*) FROM refund_requests
                     WHERE status = 'PENDING')
                    AS pending_refunds,

                    (SELECT COUNT(*) FROM refund_requests
                     WHERE status = 'APPROVED')
                    AS approved_refunds,

                    (SELECT COUNT(*) FROM products
                     WHERE is_active = TRUE)
                    AS total_products,

                    (SELECT COUNT(*) FROM products
                     WHERE is_active = TRUE
                       AND stock_quantity <= 10)
                    AS low_stock_products
                """
            )

            return cur.fetchone()


def get_recent_orders(staff_id, limit=10):
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("Limit must be a whole number.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    o.id,
                    o.order_number,
                    c.full_name AS customer_name,
                    o.status,
                    o.payment_status,
                    o.total_aed,
                    o.created_at
                FROM customer_orders o
                JOIN customers c ON c.id = o.customer_id
                ORDER BY o.created_at DESC
                LIMIT %s
                """,
                (limit,)
            )

            return cur.fetchall()


def get_recent_activity(staff_id, limit=10):
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("Limit must be a whole number.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    id,
                    actor_type,
                    actor_id,
                    action,
                    entity_type,
                    entity_id,
                    details,
                    created_at
                FROM audit_logs
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,)
            )

            return cur.fetchall()
