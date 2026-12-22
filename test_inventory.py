
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.inventory import (
    get_all_inventory,
    search_inventory,
    update_stock
)


def main():
    print("\n=== SENTINEL INVENTORY MANAGEMENT TEST ===")

    admin = authenticate_staff(
        "admin@kshv.com",
        input("Enter admin password: ")
    )

    if not admin:
        print("Staff authentication: FAIL")
        return

    staff_id = admin["id"]

    print("\n1. Testing staff authentication...")
    print("Role:", admin["role"])
    print("Authentication: PASS")

    print("\n2. Testing inventory retrieval...")

    inventory = get_all_inventory(staff_id)

    print("Total products:", len(inventory))
    print("Inventory retrieval:", "PASS" if inventory else "FAIL")

    if not inventory:
        return

    product = inventory[0]
    product_id = product["id"]

    print("\n3. Testing product search...")

    results = search_inventory(staff_id, "Glossy Ceramic")

    print("Search results:", len(results))
    print("Product search:", "PASS" if results else "FAIL")

    print("\n4. Testing stock update...")

    old_stock = product["stock_quantity"]
    new_stock = old_stock + 5

    updated = update_stock(
        staff_id,
        product_id,
        new_stock,
        "Inventory replenishment test."
    )

    print("Previous stock:", updated["old_quantity"])
    print("New stock:", updated["new_quantity"])
    print(
        "Stock update:",
        "PASS" if updated["new_quantity"] == new_stock else "FAIL"
    )

    print("\n5. Testing negative stock protection...")

    try:
        update_stock(
            staff_id,
            product_id,
            -10,
            "Invalid negative stock test."
        )
        print("Negative stock protection: FAIL")

    except ValueError:
        print("Negative stock protection: PASS")

    print("\n6. Testing unchanged stock protection...")

    try:
        update_stock(
            staff_id,
            product_id,
            new_stock,
            "Unchanged stock test."
        )
        print("Unchanged stock protection: FAIL")

    except ValueError:
        print("Unchanged stock protection: PASS")

    print("\n7. Testing unauthorized access...")

    try:
        get_all_inventory(999999)
        print("Unauthorized access: FAIL")

    except PermissionError:
        print("Unauthorized access: PASS")

    print("\n8. Restoring original stock...")

    restored = update_stock(
        staff_id,
        product_id,
        old_stock,
        "Restore original stock after testing."
    )

    print(
        "Stock restoration:",
        "PASS" if restored["new_quantity"] == old_stock else "FAIL"
    )

    print("\n=== INVENTORY TEST COMPLETED ===")


if __name__ == "__main__":
    main()
