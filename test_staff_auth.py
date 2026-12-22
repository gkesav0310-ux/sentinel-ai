
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import (
    authenticate_staff,
    create_staff_user,
    list_staff_users
)


def main():
    print("\n=== SENTINEL STAFF AUTH TEST ===")

    # Authenticate the existing admin
    admin = authenticate_staff(
        "admin@kshv.com",
        "Password@321"
    )

    if not admin:
        print("Admin login failed.")
        return

    admin_id = admin["id"]

    print("Admin login: PASS")

    # Create support agent
    print("\n1. Creating SUPPORT_AGENT...")

    support = create_staff_user(
        actor_id=admin_id,
        full_name="Support Agent",
        email="support@sentinel.local",
        password="SupportTest@2026",
        role="SUPPORT_AGENT"
    )

    print("Support account created:", support["id"])

    # Create order manager
    print("\n2. Creating ORDER_MANAGER...")

    manager = create_staff_user(
        actor_id=admin_id,
        full_name="Order Manager",
        email="manager@sentinel.local",
        password="ManagerTest@2026",
        role="ORDER_MANAGER"
    )

    print("Manager account created:", manager["id"])

    # Test support login
    print("\n3. Testing SUPPORT_AGENT login...")

    support_login = authenticate_staff(
        "support@sentinel.local",
        "SupportTest@2026"
    )

    print(
        "Support login:",
        "PASS" if support_login else "FAIL"
    )

    # Test manager login
    print("\n4. Testing ORDER_MANAGER login...")

    manager_login = authenticate_staff(
        "manager@sentinel.local",
        "ManagerTest@2026"
    )

    print(
        "Manager login:",
        "PASS" if manager_login else "FAIL"
    )

    # Test role restrictions
    print("\n5. Testing role restrictions...")

    try:
        create_staff_user(
            actor_id=support_login["id"],
            full_name="Unauthorized User",
            email="unauthorized@sentinel.local",
            password="Unauthorized@2026",
            role="ORDER_MANAGER"
        )

        print("Role restriction: FAIL")

    except PermissionError:
        print("Role restriction: PASS")

    # List staff
    print("\n6. Listing staff accounts...")

    staff = list_staff_users(admin_id)

    for member in staff:
        print(
            member["full_name"],
            "|",
            member["email"],
            "|",
            member["role"]
        )

    print("\n=== STAFF AUTH TEST COMPLETED ===")


if __name__ == "__main__":
    main()
