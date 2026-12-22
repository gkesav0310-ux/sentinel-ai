
from commerce.db import get_connection


def get_all_products():
    """
    Returns all active ceramic products.
    """

    with get_connection() as conn:
        products = conn.execute(
            """
            SELECT
                id,
                sku,
                product_label,
                name,
                description,
                category,
                price_aed,
                stock_quantity,
                image_url
            FROM products
            WHERE is_active = TRUE
            ORDER BY id
            """
        ).fetchall()

    return products


def get_product_by_id(product_id):
    """
    Returns one active product by its database ID.
    """

    with get_connection() as conn:
        product = conn.execute(
            """
            SELECT
                id,
                sku,
                product_label,
                name,
                description,
                category,
                price_aed,
                stock_quantity,
                image_url
            FROM products
            WHERE id = %s
              AND is_active = TRUE
            """,
            (product_id,)
        ).fetchone()

    return product


def get_products_by_category(category):
    """
    Returns active products belonging to a category.
    """

    with get_connection() as conn:
        products = conn.execute(
            """
            SELECT
                id,
                sku,
                product_label,
                name,
                description,
                category,
                price_aed,
                stock_quantity,
                image_url
            FROM products
            WHERE is_active = TRUE
              AND LOWER(category) = LOWER(%s)
            ORDER BY name
            """,
            (category,)
        ).fetchall()

    return products


def search_products(search_term):
    """
    Searches products by name, SKU, description or category.
    """

    search_term = search_term.strip()

    if not search_term:
        return get_all_products()

    pattern = f"%{search_term}%"

    with get_connection() as conn:
        products = conn.execute(
            """
            SELECT
                id,
                sku,
                product_label,
                name,
                description,
                category,
                price_aed,
                stock_quantity,
                image_url
            FROM products
            WHERE is_active = TRUE
              AND (
                  name ILIKE %s
                  OR sku ILIKE %s
                  OR description ILIKE %s
                  OR category ILIKE %s
              )
            ORDER BY name
            """,
            (pattern, pattern, pattern, pattern)
        ).fetchall()

    return products
