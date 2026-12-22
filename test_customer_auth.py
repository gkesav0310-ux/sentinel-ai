
from dotenv import load_dotenv
load_dotenv()

from commerce.auth import (
    register_customer,
    authenticate_customer,
    verify_password
)


def main():

    print("\n=== SENTINEL CUSTOMER AUTH TEST ===")

    email = input("Test email: ").strip()
    mobile = input("Test mobile: ").strip()

    password = "SentinelTest@2026"

    print("\n1. Registering customer...")

    try:
        customer = register_customer(
            full_name="Sentinel Test Customer",
            email=email,
            mobile=mobile,
            password=password
        )

        print("Registration successful!")
        print("Customer ID:", customer["id"])

    except ValueError as error:
        print("Registration message:", error)

    print("\n2. Testing correct login...")

    logged_in = authenticate_customer(
        email,
        password
    )

    print("Login successful:", logged_in is not None)

    print("\n3. Testing incorrect password...")

    incorrect_login = authenticate_customer(
        email,
        "WrongPassword123"
    )

    print("Incorrect password rejected:", incorrect_login is None)

    print("\n4. Testing password hashing...")

    print(
        "Password verification:",
        verify_password(
            password,
            # Hash verification is tested through registration/login.
            get_stored_hash(email)
        )
    )


def get_stored_hash(email):

    from commerce.db import get_connection

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT password_hash
            FROM customers
            WHERE email = %s
            """,
            (email.lower(),)
        ).fetchone()

    return row["password_hash"]


if __name__ == "__main__":
    main()
