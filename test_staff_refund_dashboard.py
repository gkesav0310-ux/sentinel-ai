
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.staff_refunds import (
    get_pending_refunds,
    get_refund_details,
)


def run_test():
    print("\n=== STAFF REFUND DASHBOARD TEST ===")

    staff = authenticate_staff(
        "admin@kshv.com",
        "Password@321",
    )

    assert staff is not None
    staff_id = staff["id"]

    print("1. Staff authentication: PASS")

    refunds = get_pending_refunds(staff_id)

    assert isinstance(refunds, list)

    print(
        f"2. Pending refund retrieval: PASS "
        f"({len(refunds)} requests)"
    )

    if refunds:
        refund_id = refunds[0]["id"]

        details = get_refund_details(staff_id, refund_id)

        assert details is not None

        print(f"3. Refund #{refund_id} details retrieval: PASS")

    print("\n=== ALL REFUND DASHBOARD TESTS PASSED ===")


if __name__ == "__main__":
    run_test()
