
import secrets
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from psycopg.types.json import Jsonb

from commerce.db import get_connection


ALLOWED_PAYMENT_METHODS = {
    "DEMO_ONLINE",
    "CASH_ON_DELIVERY"
}


def _normalize_cart(cart_items):
    if not isinstance(cart_items, (list, tuple)) or not cart_items:
        raise ValueError("Your shopping cart is empty.")

    quantities = {}

    for item in cart_items:
        if not isinstance(item, dict):
            raise ValueError("Invalid cart item.")

        try:
            product_id = int(item["product_id"])
            quantity = int(item["quantity"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("Invalid product or quantity.")

        if product_id <= 0 or quantity <= 0:
            raise ValueError("Product ID and quantity must be positive.")

        quantities[product_id] = (
            quantities.get(product_id, 0) + quantity
        )

    return quantities


def create_order(
    customer_id,
    cart_items,
    shipping_address,
    payment_method="DEMO_ONLINE",
    shipping_aed=Decimal("0.00")
):
    """
    Creates an order using database prices and stock.

    DEMO_ONLINE is a simulated payment method.
    No real payment or card details are processed.
    """

    try:
        customer_id = int(customer_id)
        shipping_aed = Decimal(str(shipping_aed))
    except (TypeError, ValueError, InvalidOperation):
        raise ValueError("Invalid checkout information.")

    if customer_id <= 0:
        raise ValueError("Invalid customer.")

    if not shipping_aed.is_finite() or shipping_aed < 0:
        raise ValueError("Invalid shipping amount.")

    shipping_aed = shipping_aed.quantize(Decimal("0.01"))

    shipping_address = (
        shipping_address.strip()
        if isinstance(shipping_address, str)
        else ""
    )

    if not shipping_address:
        raise ValueError("Enter your shipping address.")

    payment_method = payment_method.strip().upper()

    if payment_method not in ALLOWED_PAYMENT_METHODS:
        raise ValueError("Invalid demo payment method.")

    quantities = _normalize_cart(cart_items)

    subtotal = Decimal("0.00")
    order_items = []

    order_number = (
        "SNT-"
        + datetime.now(timezone.utc).strftime("%Y%m%d")
        + "-"
        + secrets.token_hex(4).upper()
    )

    is_demo_payment = payment_method == "DEMO_ONLINE"

    payment_status = "PAID" if is_demo_payment else "PENDING"
    payment_record_status = (
        "SUCCESS" if is_demo_payment else "PENDING"
    )

    with get_connection() as conn:

        # Verify customer account.
        customer = conn.execute(
            """
            SELECT id
            FROM customers
            WHERE id = %s
              AND is_active = TRUE
            """,
            (customer_id,)
        ).fetchone()

        if not customer:
            raise ValueError("Customer account is unavailable.")

        # Lock products in a consistent order to protect stock.
        for product_id in sorted(quantities):

            product = conn.execute(
                """
                SELECT
                    id,
                    name,
                    price_aed,
                    stock_quantity,
                    is_active
                FROM products
                WHERE id = %s
                FOR UPDATE
                """,
                (product_id,)
            ).fetchone()

            if not product or not product["is_active"]:
                raise ValueError(
                    f"Product {product_id} is unavailable."
                )

            quantity = quantities[product_id]

            if product["stock_quantity"] < quantity:
                raise ValueError(
                    f"Insufficient stock for {product['name']}. "
                    f"Available: {product['stock_quantity']}."
                )

            unit_price = Decimal(str(product["price_aed"]))
            line_total = unit_price * quantity

            subtotal += line_total

            order_items.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total
            })

        subtotal = subtotal.quantize(Decimal("0.01"))
        total = (subtotal + shipping_aed).quantize(
            Decimal("0.01")
        )

        # Create order.
        order = conn.execute(
            """
            INSERT INTO customer_orders (
                order_number,
                customer_id,
                status,
                subtotal_aed,
                shipping_aed,
                total_aed,
                payment_status,
                shipping_address
            )
            VALUES (%s, %s, 'PLACED', %s, %s, %s, %s, %s)
            RETURNING id, order_number, created_at
            """,
            (
                order_number,
                customer_id,
                subtotal,
                shipping_aed,
                total,
                payment_status,
                shipping_address
            )
        ).fetchone()

        # Insert order items and reduce stock.
        for item in order_items:

            conn.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    quantity,
                    unit_price_aed,
                    line_total_aed
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    order["id"],
                    item["product_id"],
                    item["product_name"],
                    item["quantity"],
                    item["unit_price"],
                    item["line_total"]
                )
            )

            conn.execute(
                """
                UPDATE products
                SET stock_quantity = stock_quantity - %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    item["quantity"],
                    item["product_id"]
                )
            )

        # Record initial order status.
        conn.execute(
            """
            INSERT INTO order_events (
                order_id,
                status,
                note
            )
            VALUES (%s, 'PLACED', %s)
            """,
            (
                order["id"],
                "Customer order successfully placed."
            )
        )

        # Record demo payment or cash-on-delivery selection.
        payment_reference = (
            "PAY-" + secrets.token_hex(8).upper()
        )

        conn.execute(
            """
            INSERT INTO payments (
                order_id,
                amount_aed,
                payment_method,
                status,
                reference
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                order["id"],
                total,
                payment_method,
                payment_record_status,
                payment_reference
            )
        )

        # Audit record.
        conn.execute(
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
                'ORDER_CREATED',
                'CUSTOMER_ORDER',
                %s,
                %s
            )
            """,
            (
                customer_id,
                str(order["id"]),
                Jsonb({
                    "order_number": order_number,
                    "total_aed": str(total),
                    "payment_method": payment_method
                })
            )
        )

    return {
        "id": order["id"],
        "order_number": order["order_number"],
        "subtotal_aed": subtotal,
        "shipping_aed": shipping_aed,
        "total_aed": total,
        "status": "PLACED",
        "payment_status": payment_status,
        "payment_method": payment_method,
        "items": order_items,
        "created_at": order["created_at"]
    }


def get_customer_orders(customer_id):
    """
    Returns orders belonging only to the specified customer.
    """

    with get_connection() as conn:
        orders = conn.execute(
            """
            SELECT
                id,
                order_number,
                status,
                subtotal_aed,
                shipping_aed,
                total_aed,
                payment_status,
                expected_delivery,
                created_at
            FROM customer_orders
            WHERE customer_id = %s
            ORDER BY created_at DESC
            """,
            (customer_id,)
        ).fetchall()

    return orders


def get_customer_order_details(customer_id, order_id):
    """
    Retrieves an order only if it belongs to this customer.
    """

    with get_connection() as conn:

        order = conn.execute(
            """
            SELECT
                id,
                order_number,
                status,
                subtotal_aed,
                shipping_aed,
                total_aed,
                payment_status,
                shipping_address,
                expected_delivery,
                created_at
            FROM customer_orders
            WHERE id = %s
              AND customer_id = %s
            """,
            (order_id, customer_id)
        ).fetchone()

        if not order:
            return None

        items = conn.execute(
            """
            SELECT
                product_id,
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
            SELECT status, note, created_at
            FROM order_events
            WHERE order_id = %s
            ORDER BY created_at
            """,
            (order["id"],)
        ).fetchall()

    return {
        "order": order,
        "items": items,
        "events": events
    }
