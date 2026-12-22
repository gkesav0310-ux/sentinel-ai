
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.staff_refunds import (
    get_pending_refunds,
    get_refund_details,
    review_refund
)


def main():
    print("\n=== SENTINEL STAFF REFUND TEST ===")

    print("\n1. Testing staff authentication...")

    admin = authenticate_staff(
        "admin@kshv.com",
        input("Enter admin password: ")
    )

    if not admin:
        print("Staff authentication: FAIL")
        return

    staff_id = admin["id"]

    print("Staff:", admin["full_name"])
    print("Role:", admin["role"])
    print("Staff authentication: PASS")

    print("\n2. Testing pending refund retrieval...")

    pending = get_pending_refunds(staff_id)

    print("Pending requests:", len(pending))
    print(
        "Pending refund retrieval:",
        "PASS" if pending else "FAIL"
    )

    if not pending:
        return

    refund_id = pending[0]["refund_id"]

    print("\n3. Testing refund details...")

    details = get_refund_details(staff_id, refund_id)

    print("Refund ID:", details["refund_id"])
    print("Order:", details["order_number"])
    print("Amount: AED", details["amount_aed"])
    print(
        "Refund details:",
        "PASS" if details else "FAIL"
    )

    print("\n4. Testing human refund approval...")

    result = review_refund(
        staff_id,
        refund_id,
        "APPROVED",
        "Reviewed and approved for the demo."
    )

    print("Decision:", result["decision"])
    print(
        "Refund review:",
        "PASS" if result["decision"] == "APPROVED" else "FAIL"
    )

    print("\n5. Testing reviewed refund status...")

    updated = get_refund_details(staff_id, refund_id)

    print("Current status:", updated["status"])
    print(
        "Review persistence:",
        "PASS" if updated["status"] == "APPROVED" else "FAIL"
    )

    print("\n6. Testing duplicate review protection...")

    try:
        review_refund(
            staff_id,
            refund_id,
            "REJECTED",
            "Attempting a second review."
        )
        print("Duplicate review protection: FAIL")

    except ValueError:
        print("Duplicate review protection: PASS")

    print("\n7. Testing unauthorized staff access...")

    try:
        get_pending_refunds(999999)
        print("Unauthorized access: FAIL")

    except PermissionError:
        print("Unauthorized access: PASS")

    print("\n=== STAFF REFUND TEST COMPLETED ===")


if __name__ == "__main__":
    main()
