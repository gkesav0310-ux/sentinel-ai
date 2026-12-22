
from dotenv import load_dotenv

load_dotenv()

from commerce.catalog import (
    get_all_products,
    get_product_by_id,
    search_products
)


def main():
    print("\n=== SENTINEL PRODUCT CATALOG TEST ===")

    products = get_all_products()

    print("\n1. Total products:", len(products))

    for product in products:
        print(
            product["product_label"],
            "|",
            product["name"],
            "| AED",
            product["price_aed"],
            "| Stock:",
            product["stock_quantity"]
        )

    print("\n2. Testing product lookup...")

    product = get_product_by_id(1)

    print(
        "Product lookup:",
        "PASS" if product else "FAIL"
    )

    print("\n3. Testing product search...")

    results = search_products("ceramic")

    print("Search results:", len(results))

    print(
        "Search test:",
        "PASS" if len(results) > 0 else "FAIL"
    )

    print("\n=== CATALOG TEST COMPLETED ===")


if __name__ == "__main__":
    main()
