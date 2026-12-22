
from dotenv import load_dotenv

load_dotenv()

from commerce.refunds import (
    create_refund_request,
    get_customer_refund_requests
)


def main():
    print("\n=== SENTINEL REFUND MANAGEMENT TEST ===")

    customer_id = 1
    order_number = "SNT-20261222-5FD84EE5"

    print("\n1. Creating refund request...")

    refund = create_refund_request(
        customer_id,
        order_number,
        "Product received with visible damage."
    )

    print("Refund ID:", refund["id"])
    print("Refund amount: AED", refund["amount_aed"])
    print("Refund status:", refund["status"])
    print(
        "Refund creation:",
        "PASS" if refund["status"] == "PENDING" else "FAIL"
    )

    print("\n2. Checking refund history...")

    history = get_customer_refund_requests(customer_id)

    print("Total refund requests:", len(history))
    print(
        "Refund history:",
        "PASS" if len(history) > 0 else "FAIL"
    )

    print("\n3. Testing duplicate request protection...")

    try:
        create_refund_request(
            customer_id,
            order_number,
            "Requesting another refund."
        )
        print("Duplicate protection: FAIL")

    except ValueError:
        print("Duplicate protection: PASS")

    print("\n4. Testing ownership protection...")

    unauthorized = get_customer_refund_requests(999999)

    print(
        "Unauthorized history:",
        "PASS" if len(unauthorized) == 0 else "FAIL"
    )

    print("\n=== REFUND TEST COMPLETED ===")


if __name__ == "__main__":
    main()
