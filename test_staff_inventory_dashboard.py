
from dotenv import load_dotenv

load_dotenv()

from commerce.staff_auth import authenticate_staff
from commerce.inventory import (
    get_all_inventory,
    search_inventory,
)


def run_test():
    print("\n=== STAFF INVENTORY DASHBOARD TEST ===")

    staff = authenticate_staff(
        "admin@kshv.com",
        "Password@321",
    )

    assert staff is not None
    staff_id = staff["id"]

    print("1. Staff authentication: PASS")

    inventory = get_all_inventory(staff_id)

    assert isinstance(inventory, list)
    print(f"2. Inventory retrieval: PASS ({len(inventory)} products)")

    if inventory:
        first_product = inventory[0]
        print(
            f"   Sample product: "
            f"{first_product.get('product_label', first_product.get('name'))}"
        )

        sku = first_product.get("sku")

        if sku:
            results = search_inventory(staff_id, sku)

            assert isinstance(results, list)
            assert len(results) >= 1

            print("3. Product search by SKU: PASS")

    print("\n=== ALL INVENTORY DASHBOARD TESTS PASSED ===")


if __name__ == "__main__":
    run_test()
