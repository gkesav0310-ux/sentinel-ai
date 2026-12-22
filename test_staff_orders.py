
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.staff_orders import (
    get_all_orders,
    search_order,
    update_order_status
)


def main():
    print("\n=== SENTINEL STAFF ORDER MANAGEMENT TEST ===")

    # Authenticate admin
    admin = authenticate_staff(
        "admin@kshv.com",
        input("Enter admin password: ")
    )

    if not admin:
        print("Admin authentication: FAIL")
        return

    staff_id = admin["id"]

    print("\n1. Testing staff authentication...")
    print("Staff:", admin["full_name"])
    print("Role:", admin["role"])
    print("Staff authentication: PASS")

    print("\n2. Testing all orders retrieval...")

    orders = get_all_orders(staff_id)

    print("Total orders:", len(orders))
    print("Order retrieval:", "PASS" if orders else "FAIL")

    print("\n3. Testing order search...")

    order_number = "SNT-20261222-5FD84EE5"

    result = search_order(staff_id, order_number)

    print("Order found:", bool(result))
    print("Order search:", "PASS" if result else "FAIL")

    if not result:
        return

    print("\n4. Testing order status update...")

    updated = update_order_status(
        staff_id,
        order_number,
        "PROCESSING",
        "Order processing started."
    )

    print("Previous status:", updated["old_status"])
    print("New status:", updated["new_status"])
    print(
        "Status update:",
        "PASS" if updated["new_status"] == "PROCESSING" else "FAIL"
    )

    print("\n5. Testing updated order history...")

    refreshed = search_order(staff_id, order_number)

    latest_status = refreshed["order"]["status"]

    print("Current status:", latest_status)
    print(
        "Order event history:",
        "PASS" if any(
            event["status"] == "PROCESSING"
            for event in refreshed["events"]
        ) else "FAIL"
    )

    print("\n6. Testing unauthorized staff access...")

    try:
        get_all_orders(999999)
        print("Unauthorized access: FAIL")
    except PermissionError:
        print("Unauthorized access: PASS")

    print("\n=== STAFF ORDER TEST COMPLETED ===")


if __name__ == "__main__":
    main()
