from dotenv import load_dotenv
load_dotenv()


from commerce.staff_auth import authenticate_staff
from commerce.analytics import (
    get_dashboard_analytics,
    get_recent_orders,
    get_recent_activity,
)


def run_test():
    print("\n=== SENTINEL STAFF DASHBOARD TEST ===")

    staff = authenticate_staff(
        "admin@kshv.com",
        "Password@321",
    )

    assert staff is not None, "Staff login failed"
    print("1. Staff authentication: PASS")

    staff_id = staff["id"]

    analytics = get_dashboard_analytics(staff_id)

    assert analytics is not None
    print("2. Dashboard analytics retrieval: PASS")

    print("\nDashboard Metrics:")
    for key, value in analytics.items():
        print(f"{key}: {value}")

    orders = get_recent_orders(staff_id, limit=5)
    assert isinstance(orders, list)
    print(f"\n3. Recent orders retrieval: PASS ({len(orders)} records)")

    activities = get_recent_activity(staff_id, limit=5)
    assert isinstance(activities, list)
    print(f"4. Recent activity retrieval: PASS ({len(activities)} records)")

    print("\n=== ALL STAFF DASHBOARD TESTS PASSED ===")


if __name__ == "__main__":
    run_test()
