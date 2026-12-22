
from dotenv import load_dotenv

load_dotenv()

from commerce.orders import (
    create_order,
    get_customer_orders,
    get_customer_order_details
)

from commerce.catalog import get_product_by_id


def main():
    print("\n=== SENTINEL ORDER TEST ===")

    customer_id = 1
    product_id = 1
    quantity = 1

    # Check stock before checkout.
    product_before = get_product_by_id(product_id)

    if not product_before:
        print("Product not found.")
        return

    stock_before = product_before["stock_quantity"]

    print("\n1. Stock before order:", stock_before)

    # Create test order.
    print("\n2. Creating test order...")

    order = create_order(
        customer_id=customer_id,
        cart_items=[
            {
                "product_id": product_id,
                "quantity": quantity
            }
        ],
        shipping_address="Test Address, UAE",
        payment_method="DEMO_ONLINE"
    )

    print("Order created:", order["order_number"])
    print("Subtotal: AED", order["subtotal_aed"])
    print("Total: AED", order["total_aed"])
    print("Payment status:", order["payment_status"])

    # Verify stock deduction.
    print("\n3. Checking stock deduction...")

    product_after = get_product_by_id(product_id)

    stock_after = product_after["stock_quantity"]

    print("Stock after order:", stock_after)

    print(
        "Stock deduction:",
        "PASS" if stock_after == stock_before - quantity else "FAIL"
    )

    # Verify customer order history.
    print("\n4. Checking customer order history...")

    orders = get_customer_orders(customer_id)

    print("Total customer orders:", len(orders))

    # Verify order details.
    print("\n5. Checking order details...")

    details = get_customer_order_details(
        customer_id,
        order["id"]
    )

    print(
        "Order details:",
        "PASS" if details and len(details["items"]) == 1 else "FAIL"
    )

    # Verify ownership restriction.
    print("\n6. Checking customer ownership...")

    unauthorized = get_customer_order_details(
        999999,
        order["id"]
    )

    print(
        "Unauthorized access:",
        "PASS" if unauthorized is None else "FAIL"
    )

    print("\n=== ORDER TEST COMPLETED ===")


if __name__ == "__main__":
    main()
