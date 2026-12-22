
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.staff_orders import (
    get_all_orders,
    search_order,
)


def run_test():
    print("\n=== STAFF ORDER MANAGEMENT TEST ===")

    staff = authenticate_staff(
        "admin@kshv.com",
        "Password@321",
    )

    assert staff is not None
    staff_id = staff["id"]

    print("1. Staff authentication: PASS")

    orders = get_all_orders(staff_id)

    assert isinstance(orders, list)
    print(f"2. Retrieve all orders: PASS ({len(orders)} orders)")

    if orders:
        order_number = orders[0]["order_number"]

        result = search_order(staff_id, order_number)

        assert result is not None
        print(f"3. Search order {order_number}: PASS")

        assert "order" in result
        print("4. Order details retrieval: PASS")

    print("\n=== ALL TESTS PASSED ===")


if __name__ == "__main__":
    run_test()
