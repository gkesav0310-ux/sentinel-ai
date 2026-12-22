
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.analytics import (
    get_dashboard_analytics,
    get_recent_orders,
    get_recent_activity
)


def main():
    print("\n=== SENTINEL ANALYTICS TEST ===")

    print("\n1. Testing staff authentication...")

    admin = authenticate_staff(
        "admin@kshv.com",
        input("Enter admin password: ")
    )

    if not admin:
        print("Authentication: FAIL")
        return

    staff_id = admin["id"]

    print("Staff:", admin["full_name"])
    print("Authentication: PASS")

    print("\n2. Testing dashboard analytics...")

    analytics = get_dashboard_analytics(staff_id)

    for key, value in analytics.items():
        print(f"{key}: {value}")

    print(
        "Dashboard analytics:",
        "PASS" if analytics is not None else "FAIL"
    )

    print("\n3. Testing recent orders...")

    orders = get_recent_orders(staff_id, 10)

    print("Recent orders:", len(orders))
    print(
        "Recent orders retrieval:",
        "PASS" if orders else "FAIL"
    )

    print("\n4. Testing recent activity...")

    activities = get_recent_activity(staff_id, 10)

    print("Recent activities:", len(activities))
    print(
        "Activity retrieval:",
        "PASS" if activities else "FAIL"
    )

    print("\n5. Testing invalid limit protection...")

    try:
        get_recent_orders(staff_id, 500)
        print("Invalid limit protection: FAIL")
    except ValueError:
        print("Invalid limit protection: PASS")

    print("\n6. Testing unauthorized access...")

    try:
        get_dashboard_analytics(999999)
        print("Unauthorized access: FAIL")
    except PermissionError:
        print("Unauthorized access: PASS")

    print("\n=== ANALYTICS TEST COMPLETED ===")


if __name__ == "__main__":
    main()
