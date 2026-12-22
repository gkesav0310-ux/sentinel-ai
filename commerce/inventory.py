
from psycopg.types.json import Jsonb

from commerce.db import get_connection


ALLOWED_ROLES = ("ADMIN", "ORDER_MANAGER")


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

    if staff["role"] not in ALLOWED_ROLES:
        raise PermissionError(
            "You are not authorized to manage inventory."
        )

    return staff


def get_all_inventory(staff_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    id,
                    sku,
                    product_label,
                    name,
                    category,
                    price_aed,
                    stock_quantity,
                    is_active
                FROM products
                ORDER BY id
                """
            )

            return cur.fetchall()


def search_inventory(staff_id, search_term):
    search_term = search_term.strip()

    with get_connection() as conn:
        with conn.cursor() as cur:
            _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT
                    id,
                    sku,
                    product_label,
                    name,
                    category,
                    price_aed,
                    stock_quantity,
                    is_active
                FROM products
                WHERE sku ILIKE %s
                   OR name ILIKE %s
                   OR product_label ILIKE %s
                ORDER BY id
                """,
                (
                    f"%{search_term}%",
                    f"%{search_term}%",
                    f"%{search_term}%"
                )
            )

            return cur.fetchall()


def update_stock(staff_id, product_id, new_quantity, reason):
    if isinstance(new_quantity, bool) or not isinstance(new_quantity, int):
        raise ValueError("Stock quantity must be a whole number.")

    if new_quantity < 0:
        raise ValueError("Stock quantity cannot be negative.")

    reason = reason.strip()

    if len(reason) < 5:
        raise ValueError("Please provide a valid stock update reason.")

    with get_connection() as conn:
        with conn.cursor() as cur:

            staff = _verify_staff(cur, staff_id)

            cur.execute(
                """
                SELECT id, sku, name, stock_quantity
                FROM products
                WHERE id = %s
                FOR UPDATE
                """,
                (product_id,)
            )

            product = cur.fetchone()

            if not product:
                raise ValueError("Product not found.")

            old_quantity = product["stock_quantity"]

            if old_quantity == new_quantity:
                raise ValueError("Stock quantity is unchanged.")

            cur.execute(
                """
                UPDATE products
                SET stock_quantity = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (new_quantity, product_id)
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
                    'INVENTORY_UPDATED',
                    'PRODUCT',
                    %s,
                    %s
                )
                """,
                (
                    staff_id,
                    product_id,
                    Jsonb({
                        "sku": product["sku"],
                        "product_name": product["name"],
                        "old_quantity": old_quantity,
                        "new_quantity": new_quantity,
                        "reason": reason,
                        "updated_by": staff["full_name"]
                    })
                )
            )

    return {
        "product_id": product_id,
        "product_name": product["name"],
        "old_quantity": old_quantity,
        "new_quantity": new_quantity,
        "updated_by": staff["full_name"]
    }
