
from dotenv import load_dotenv

load_dotenv()

from commerce.customer import (
    get_customer_profile,
    update_customer_profile,
    get_customer_purchase_history,
    track_customer_order
)


def main():
    print("\n=== SENTINEL CUSTOMER PROFILE TEST ===")

    customer_id = 1

    # 1. Retrieve profile
    print("\n1. Testing customer profile...")

    profile = get_customer_profile(customer_id)

    if not profile:
        print("Customer not found.")
        return

    print("Customer:", profile["full_name"])
    print("Email:", profile["email"])
    print("Profile retrieval: PASS")

    # 2. Update profile
    print("\n2. Testing profile update...")

    updated = update_customer_profile(
        customer_id,
        profile["full_name"],
        profile["mobile"]
    )

    print(
        "Profile update:",
        "PASS" if updated else "FAIL"
    )

    # 3. Purchase history
    print("\n3. Testing purchase history...")

    history = get_customer_purchase_history(customer_id)

    print("Total purchases:", len(history))

    print(
        "Purchase history:",
        "PASS" if len(history) > 0 else "FAIL"
    )

    # 4. Order tracking
    print("\n4. Testing order tracking...")

    order_number = history[0]["order_number"]

    tracking = track_customer_order(
        customer_id,
        order_number
    )

    print("Tracking order:", order_number)

    print(
        "Order tracking:",
        "PASS" if tracking else "FAIL"
    )

    # 5. Ownership protection
    print("\n5. Testing ownership protection...")

    unauthorized = track_customer_order(
        999999,
        order_number
    )

    print(
        "Unauthorized tracking:",
        "PASS" if unauthorized is None else "FAIL"
    )

    print("\n=== CUSTOMER PROFILE TEST COMPLETED ===")


if __name__ == "__main__":
    main()
