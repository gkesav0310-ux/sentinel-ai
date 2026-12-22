
import os

from dotenv import load_dotenv

from commerce.staff_auth import (
    bootstrap_admin,
    authenticate_staff
)


def main():
    load_dotenv()

    name = os.getenv("ADMIN_NAME")
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")

    if not all([name, email, password]):
        print("ERROR: Admin settings are missing from .env")
        return

    print("\n=== SENTINEL ADMIN BOOTSTRAP ===")

    admin = bootstrap_admin(name, email, password)

    if admin is None:
        print("An ADMIN account already exists.")
        print("No new admin account was created.")
    else:
        print("First ADMIN account created successfully!")
        print("Admin ID:", admin["id"])
        print("Admin email:", admin["email"])
        print("Admin role:", admin["role"])

    print("\nTesting admin login...")

    logged_in = authenticate_staff(email, password)

    if logged_in:
        print("Admin login: PASS")
        print("Authenticated role:", logged_in["role"])
    else:
        print("Admin login: FAIL")


if __name__ == "__main__":
    main()
