import base64
import html
import streamlit as st

from commerce.auth import register_customer, authenticate_customer
from commerce.catalog import get_all_products
from commerce.orders import create_order, get_customer_orders
from commerce.customer import (
    get_customer_profile,
    update_customer_profile,
    track_customer_order,
)
from commerce.refunds import create_refund_request


# ---------------------------------------------------------
# DESIGN SETTINGS
# ---------------------------------------------------------


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

HERO_IMAGE = PROJECT_ROOT / "assets" / "homepage" / "home.jpg"
def get_image_data_uri(image_path):
    if not image_path.is_file():
        return ""

    image_bytes = image_path.read_bytes()
    encoded = base64.b64encode(image_bytes).decode("utf-8")

    return f"data:image/jpeg;base64,{encoded}"

PRODUCT_IMAGES = {
    "glossy ceramic floor tiles": "glossy_floor_tiles.jpg",
    "matte ceramic wall tiles": "matte_wall_tiles.jpg",
    "wood effect ceramic tiles": "wood_effect_tiles.jpg",
    "decorative ceramic tiles": "decorative_tiles.jpg",
    "marble effect tiles": "marble_effect_tiles.jpg",
    "ceramic wash basin": "wash_basin.jpg",
    "ceramic toilet suite": "toilet_suite.jpg",
    "ceramic kitchen sink": "kitchen_sink.jpg",
    "countertop vessel basin": "vessel_basin.jpg",
    "outdoor anti-slip tiles": "outdoor_tiles.jpg",
}


def get_product_image(product):
    """Return the matching local image for a ceramic product."""

    product_name = (
        product.get("product_label")
        or product.get("name")
        or ""
    ).strip().lower()

    filename = PRODUCT_IMAGES.get(product_name)

    if filename:
        image_path = PROJECT_ROOT / "assets" / "products" / filename

        if image_path.is_file():
            return str(image_path)

    return None





def apply_store_design():

    dark_mode = st.session_state.get("sentinel_dark_mode", True)

    if dark_mode:
        palette = {
            "background": "#0b1020",
            "foreground": "#e5e7eb",
            "heading": "#f1f5f9",
            "secondary": "#aab4c5",
            "card": "#151e30",
            "border": "#29364a",
            "input": "#111a2b",
            "input_text": "#e5e7eb",
            "price": "#75d6a0",
            "stock": "#75d6a0",
        }
    else:
        palette = {
            "background": "#F5F2EC",
            "foreground": "#263B32",
            "heading": "#17382D",
            "secondary": "#777F78",
            "card": "#FFFDFA",
            "border": "#E6E0D7",
            "input": "#FFFDFA",
            "input_text": "#17382D",
            "price": "#145B3B",
            "stock": "#167344",
        }

    css = """
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: BG !important;
        color: FG !important;
    }

    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4 {
        color: HEADING !important;
        font-weight: 700 !important;
    }

    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] li,
    [data-testid="stMain"] span {
        color: FG;
    }

    [data-testid="stMain"] [data-testid="stCaptionContainer"],
    [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
    .section-subtitle {
        color: SECONDARY !important;
    }

    [data-testid="stMain"] [data-testid="stMetric"] {
        background: CARD !important;
        border: 1px solid BORDER !important;
        padding: 15px;
        border-radius: 13px;
    }

    [data-testid="stMain"] [data-testid="stMetricLabel"],
    [data-testid="stMain"] [data-testid="stMetricLabel"] p {
        color: SECONDARY !important;
    }

    [data-testid="stMain"] [data-testid="stMetricValue"] {
        color: HEADING !important;
    }

    /* Keep the forest-green customer sidebar */

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #102B23 0%, #183B30 100%
        ) !important;
    }

    [data-testid="stSidebar"] * {
        color: #F7F3E9 !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: transparent;
        padding: 10px 12px;
        border-radius: 10px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #34564B;
    }

    .store-brand {
        text-align: center;
        padding: 12px 0 22px;
        border-bottom: 1px solid #547065;
        margin-bottom: 22px;
    }

    .store-brand .symbol {
        font-size: 40px;
        color: #DCCFA7 !important;
    }

    .store-brand h2 {
        color: #FFFFFF !important;
        letter-spacing: 2px;
        font-size: 23px;
        margin: 0;
    }

    .store-brand p {
        color: #DCCFA7 !important;
        margin: 3px 0;
    }

    .customer-card {
        text-align: center;
        padding: 15px 5px;
        margin-bottom: 16px;
    }

    .customer-avatar {
        display: inline-flex;
        width: 62px;
        height: 62px;
        border-radius: 50%;
        background: #F4F0E8;
        color: #17352C !important;
        align-items: center;
        justify-content: center;
        font-size: 25px;
        font-weight: 800;
    }

    .customer-card h3 {
        color: #FFFFFF !important;
        margin: 10px 0 3px;
        font-size: 19px;
    }

    .customer-card p {
        color: #D3DED8 !important;
        font-size: 12px;
    }

    /* Homepage hero */

    .hero {
        min-height: 245px;
        padding: 34px;
        border-radius: 19px;
        background:
            linear-gradient(
                90deg,
                rgba(13,39,31,.96),
                rgba(13,39,31,.55),
                rgba(13,39,31,.05)
            ),
            url("HERO_PLACEHOLDER");
        background-size: cover;
        background-position: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        margin: 5px 0 22px;
    }

    .hero .eyebrow {
        color: #E5D8B6 !important;
        letter-spacing: 3px;
        font-size: 12px;
        font-weight: 600;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 35px;
        margin: 12px 0 5px;
    }

    .hero p {
        color: #F1EEE7 !important;
        font-size: 16px;
    }

    /* Product cards */

    .product-card {
        background: CARD !important;
        border: 1px solid BORDER !important;
        border-radius: 15px;
        padding: 9px;
        margin-bottom: 12px;
    }

    .product-card img {
        width: 100%;
        height: 175px;
        object-fit: cover;
        border-radius: 10px;
    }

    .product-card h4 {
        color: HEADING !important;
        font-size: 16px;
        margin: 11px 2px 3px;
    }

    .product-card .description {
        color: SECONDARY !important;
        font-size: 12px;
        min-height: 32px;
    }

    .product-card .price {
        color: PRICE !important;
        font-weight: 800;
        font-size: 19px;
    }

    .product-card .stock {
        color: STOCK !important;
        font-size: 11px;
        font-weight: 700;
    }

    /* Form inputs */

    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea,
    [data-testid="stMain"] [data-baseweb="select"] > div {
        background: INPUT !important;
        color: INPUT_TEXT !important;
        border-color: BORDER !important;
    }

    [data-testid="stMain"] input::placeholder,
    [data-testid="stMain"] textarea::placeholder {
        color: SECONDARY !important;
    }

    /* Buttons */

    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 40px;
    }

    div.stButton > button[kind="primary"] {
        background: #17382D !important;
        border-color: #17382D !important;
        color: #FFFFFF !important;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #285746 !important;
        border-color: #285746 !important;
    }

    /* Bordered containers */

    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: BORDER !important;
        border-radius: 14px !important;
    }
    """

    replacements = {
        "BG": palette["background"],
        "FG": palette["foreground"],
        "HEADING": palette["heading"],
        "SECONDARY": palette["secondary"],
        "CARD": palette["card"],
        "BORDER": palette["border"],
        "INPUT": palette["input"],
        "INPUT_TEXT": palette["input_text"],
        "PRICE": palette["price"],
        "STOCK": palette["stock"],
        "HERO_PLACEHOLDER": get_image_data_uri(HERO_IMAGE),
    }

    for key, value in replacements.items():
        css = css.replace(key, value)

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )



# ---------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------

def initialize_customer_state():
    if "customer_cart" not in st.session_state:
        st.session_state.customer_cart = {}

    if "customer_last_order" not in st.session_state:
        st.session_state.customer_last_order = None


def logout_customer():
    keys = [
        "customer_id",
        "customer_name",
        "customer_email",
        "customer_mobile",
        "customer_cart",
        "customer_last_order",
        "selected_customer_order",
        "customer_page",
        "customer_navigation",
        "customer_ai_messages",
    ]

    for key in keys:
        st.session_state.pop(key, None)

    st.session_state["app_view"] = "landing"
    st.rerun()


def render_customer_auth():
    st.markdown("## SENTINEL AI")
    st.caption("Your premium ceramic shopping destination.")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        with st.form("customer_login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")

            submitted = st.form_submit_button(
                "Login",
                type="primary",
                use_container_width=True
            )

            if submitted:
                try:
                    customer = authenticate_customer(email.strip(), password)

                    if customer:
                        st.session_state.customer_id = customer["id"]
                        st.session_state.customer_name = customer["full_name"]
                        st.session_state.customer_email = customer["email"]
                        st.session_state.customer_mobile = customer.get("mobile", "")
                        initialize_customer_state()
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

                except Exception as error:
                    st.error(f"Login failed: {error}")

    with register_tab:
        with st.form("customer_register_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email Address", key="register_email")
            mobile = st.text_input("Mobile Number")
            password = st.text_input("Create Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")

            submitted = st.form_submit_button(
                "Create Account",
                type="primary",
                use_container_width=True
            )

            if submitted:
                if not all([name, email, mobile, password]):
                    st.error("Please complete all fields.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                else:
                    try:
                        customer = register_customer(
                            full_name=name.strip(),
                            email=email.strip(),
                            mobile=mobile.strip(),
                            password=password
                        )

                        st.session_state.customer_id = customer["id"]
                        st.session_state.customer_name = customer["full_name"]
                        st.session_state.customer_email = customer["email"]
                        st.session_state.customer_mobile = customer.get("mobile", "")
                        initialize_customer_state()
                        st.rerun()

                    except Exception as error:
                        st.error(f"Registration failed: {error}")


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

def render_customer_sidebar():
    customer_name = st.session_state.customer_name
    customer_email = st.session_state.customer_email

    with st.sidebar:
        st.markdown("""
        <div class="store-brand">
            <div class="symbol">◆</div>
            <h2>SENTINEL AI</h2>
            <p>Ceramic Store</p>
        </div>
        """, unsafe_allow_html=True)

        initial = html.escape(customer_name[:1].upper())

        st.markdown(f"""
        <div class="customer-card">
            <div class="customer-avatar">{initial}</div>
            <h3>{html.escape(customer_name)}</h3>
            <p>{html.escape(customer_email)}</p>
        </div>
        """, unsafe_allow_html=True)

        page = st.radio(
            "Navigation",
            [
                "Overview",
                "Shop",
                "My Cart",
                "My Orders",
                "My Profile",
                "AI Assistant"
            ],
            key="customer_navigation",
            label_visibility="collapsed"
        )

        st.divider()

        st.caption("BETTER SPACES. BRIGHTER LIVING.")

        st.button(
            "↪ Logout",
            use_container_width=True,
            on_click=logout_customer,
        )

    return page


# ---------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------

def navigate_customer_page(page):
    st.session_state["customer_navigation"] = page

def render_customer_overview():
    customer_name = html.escape(st.session_state.customer_name)
    cart = st.session_state.customer_cart

    try:
        orders = get_customer_orders(st.session_state.customer_id)
    except Exception:
        orders = []

    total_orders = len(orders)
    cart_count = sum(cart.values())
    active_orders = sum(
        1 for order in orders
        if order.get("status") not in ["DELIVERED", "CANCELLED"]
    )

    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">S E N T I N E L &nbsp; A I</div>
        <h1>Welcome back, {customer_name}.</h1>
        <p>Discover premium ceramic products for your space.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        st.metric("Total Orders", total_orders)

    with b:
        st.metric("Active Orders", active_orders)

    with c:
        st.metric("Cart Items", cart_count)

    st.write("")

    left, right = st.columns([3, 2])

    with left:
        st.subheader("Your Shopping Space")
        st.caption("Everything you need, in one place.")

        with st.container(border=True):
            st.markdown("### 🛍️ Explore the Collection")
            st.write(
                "Discover ceramic tiles, bathware and beautiful "
                "finishes for your spaces."
            )

            st.button(
                "Explore Products →",
                type="primary",
                on_click=navigate_customer_page,
                args=("Shop",)
            )

    with right:
        st.subheader("Order Updates")

        if orders:
            latest = orders[0]
            st.markdown(f"**{latest['order_number']}**")
            st.write(f"Status: {latest['status']}")
            st.write(f"AED {float(latest['total_aed']):,.2f}")

            st.button(
                "View My Orders",
                on_click=navigate_customer_page,
                args=("My Orders",)
            )
        else:
            st.info("Your first order is waiting to happen!")

    st.divider()
    st.subheader("Featured collection")
    st.caption("A few favourites to get your next project started.")

    try:
        featured_products = get_all_products()[:4]
    except Exception:
        featured_products = []

    if featured_products:
        featured_columns = st.columns(4)
        for index, product in enumerate(featured_products):
            product_id = int(product["id"])
            product_name = product.get("product_label") or product.get("name") or "Ceramic product"
            image_path = get_product_image(product)
            stock = max(0, int(product.get("stock_quantity") or 0))
            price = float(product.get("price_aed") or 0)

            with featured_columns[index]:
                with st.container(border=True):
                    image_path = get_product_image(product)

                    if image_path:
            s       t.image(image_path, use_container_width=True)
                    st.markdown(f"**{product_name}**")
                    st.markdown(
                        f"<div style='color:#145B3B;font-size:18px;font-weight:800;'>AED {price:,.2f}</div>",
                        unsafe_allow_html=True,
                    )
                    if stock > 0:
                        if st.button("Add to bag", key=f"featured_add_{product_id}", use_container_width=True):
                            current = int(st.session_state.customer_cart.get(product_id, 0))
                            if current >= stock:
                                st.warning("You already have the maximum available quantity in your cart.")
                            else:
                                st.session_state.customer_cart[product_id] = current + 1
                                st.toast(f"{product_name} added to your bag.")
                                st.rerun()
                    else:
                        st.caption("Currently out of stock")


# ---------------------------------------------------------
# PRODUCT CATALOGUE
# ---------------------------------------------------------

def render_product_catalog():
    st.title("Our Ceramic Collection")
    st.markdown(
        '<p class="section-subtitle">Premium quality. Timeless design.</p>',
        unsafe_allow_html=True
    )

    try:
        products = get_all_products()
    except Exception as error:
        st.error(f"Unable to load products: {error}")
        return

    if not products:
        st.info("No products are currently available.")
        return

    search = st.text_input(
        "⌕  Search products",
        placeholder="Search for ceramic products..."
    )

    categories = sorted({
        str(product.get("category") or "Other")
        for product in products
    })

    filter_col, sort_col = st.columns([2, 1])
    with filter_col:
        category = st.selectbox(
            "Browse categories",
            ["All Categories"] + categories
        )
    with sort_col:
        sort_order = st.selectbox(
            "Sort by",
            ["Featured", "Price: Low to High", "Price: High to Low", "Name: A to Z"],
        )

    filtered = []

    for product in products:
        product_name = product.get("product_label") or product.get("name", "")

        if category != "All Categories":
            if (product.get("category") or "Other") != category:
                continue

        search_text = (
            f"{product_name} {product.get('description', '')} "
            f"{product.get('sku', '')} {product.get('category', '')}"
        ).lower()

        if search.strip() and search.strip().lower() not in search_text:
            continue

        filtered.append(product)

    if sort_order == "Price: Low to High":
        filtered.sort(key=lambda item: float(item.get("price_aed") or 0))
    elif sort_order == "Price: High to Low":
        filtered.sort(key=lambda item: float(item.get("price_aed") or 0), reverse=True)
    elif sort_order == "Name: A to Z":
        filtered.sort(key=lambda item: (item.get("product_label") or item.get("name") or "").lower())

    st.caption(f"{len(filtered)} products available")

    if not filtered:
        st.info("No products match your search.")
        return

    columns = st.columns(4)

    for index, product in enumerate(filtered):
        product_id = product["id"]
        name = product.get("product_label") or product.get("name", "Ceramic Product")
        description = product.get("description", "")
        price = float(product.get("price_aed", 0))
        stock = int(product.get("stock_quantity", 0))

        with columns[index % 4]:
            with st.container(border=True):
                image_path = get_product_image(product)

                if image_path:
                    st.image(image_path, use_container_width=True)

                st.markdown(f"**{name}**")
                st.caption(description[:85] if description else product.get("category", ""))

                st.markdown(
                    f"<div style='color:#145B3B;font-size:19px;"
                    f"font-weight:800;'>AED {price:,.2f}</div>",
                    unsafe_allow_html=True
                )

                if stock > 0:
                    st.caption(f"🟢 {stock} in stock")

                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        max_value=stock,
                        value=1,
                        key=f"product_quantity_{product_id}"
                    )

                    if st.button(
                        "🛒 Add to Cart",
                        key=f"add_product_{product_id}",
                        type="primary",
                        use_container_width=True
                    ):
                        current = st.session_state.customer_cart.get(
                            product_id, 0
                        )

                        if current + quantity > stock:
                            st.warning("Not enough stock available.")
                        else:
                            st.session_state.customer_cart[product_id] = (
                                current + quantity
                            )
                            st.toast(f"{name} added to your cart!")
                            st.rerun()
                else:
                    st.error("Out of stock")


# ---------------------------------------------------------
# SHOPPING CART AND CHECKOUT
# ---------------------------------------------------------

def render_customer_cart():
    render_order_confirmation()
    st.title("Your Shopping Bag")
    st.caption("Review your selected pieces before placing your order.")

    cart = st.session_state.customer_cart
    if not cart:
        st.info("Your cart is waiting for something beautiful.")
        st.button(
            "Continue shopping",
            type="primary",
            on_click=navigate_customer_page,
            args=("Shop",),
        )
        return

    try:
        products = get_all_products()
    except Exception as error:
        st.error(f"Could not load current product availability: {error}")
        return

    lookup = {int(product["id"]): product for product in products}
    subtotal = 0.0
    valid_items = []

    for raw_product_id, raw_quantity in list(cart.items()):
        product_id = int(raw_product_id)
        product = lookup.get(product_id)
        if not product:
            st.warning(f"Product #{product_id} is no longer available and was removed.")
            st.session_state.customer_cart.pop(raw_product_id, None)
            continue

        stock = max(0, int(product.get("stock_quantity") or 0))
        if stock == 0:
            st.warning(f"{product.get('name', 'A product')} is now out of stock.")
            st.session_state.customer_cart.pop(raw_product_id, None)
            continue

        current_quantity = max(1, min(int(raw_quantity), stock))
        name = product.get("product_label") or product.get("name") or "Ceramic product"
        price = float(product["price_aed"])
        line_total = price * current_quantity
        subtotal += line_total
        valid_items.append({"product_id": product_id, "quantity": current_quantity})

        with st.container(border=True):
            image_col, detail_col, quantity_col, total_col = st.columns([1, 3, 1.3, 1.3])
            with image_col:
                image_path = get_product_image(product)
                if image_path:
                    st.image(image_path, use_container_width=True)
            with detail_col:
                st.markdown(f"**{name}**")
                st.caption(product.get("category") or "Ceramic collection")
                st.caption(f"AED {price:,.2f} each · {stock} available")
            with quantity_col:
                quantity = st.number_input(
                    "Qty",
                    min_value=1,
                    max_value=stock,
                    value=current_quantity,
                    step=1,
                    key=f"cart_quantity_{product_id}",
                )
                if int(quantity) != int(cart.get(product_id, cart.get(str(product_id), 0))):
                    st.session_state.customer_cart[product_id] = int(quantity)
                    st.rerun()
            with total_col:
                st.markdown(f"**AED {line_total:,.2f}**")
                if st.button("Remove", key=f"remove_cart_{product_id}"):
                    st.session_state.customer_cart.pop(product_id, None)
                    st.session_state.customer_cart.pop(str(product_id), None)
                    st.rerun()

    if not valid_items:
        st.info("Your cart is empty. Browse the collection to add products.")
        return

    st.divider()
    checkout_col, summary_col = st.columns([1.4, 1])
    with summary_col:
        st.markdown("### Order summary")
        st.write(f"Items: {sum(item['quantity'] for item in valid_items)}")
        st.write(f"Subtotal: AED {subtotal:,.2f}")
        st.write("Delivery: Free")
        st.markdown(f"## AED {subtotal:,.2f}")
        st.caption("Final stock and prices are verified securely when the order is placed.")

    with checkout_col:
        st.markdown("### Delivery details")
        with st.form("customer_checkout_form"):
            address = st.text_area(
                "Delivery address",
                placeholder="Building, street, area, city and any delivery instructions...",
                height=110,
            )
            payment = st.radio(
                "Payment method",
                ["DEMO_ONLINE", "CASH_ON_DELIVERY"],
                format_func=lambda value: (
                    "Demo online payment (simulated)"
                    if value == "DEMO_ONLINE"
                    else "Cash on delivery"
                ),
            )
            confirmed = st.checkbox("I confirm that my delivery address is correct.")
            submitted = st.form_submit_button(
                "Place order",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            if len(address.strip()) < 10:
                st.error("Please enter a complete delivery address.")
            elif not confirmed:
                st.error("Please confirm your delivery details.")
            else:
                try:
                    order = create_order(
                        customer_id=st.session_state.customer_id,
                        cart_items=valid_items,
                        shipping_address=address.strip(),
                        payment_method=payment,
                        shipping_aed=0,
                    )
                    st.session_state.customer_last_order = order
                    st.session_state.customer_cart = {}
                    st.success("Your order has been placed.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
                except Exception:
                    st.error("We couldn't place your order right now. Your cart has been kept. Please try again.")

def render_order_confirmation():
    order = st.session_state.get("customer_last_order")

    if not order:
        return

    with st.container(border=True):
        st.success("Your order has been placed successfully!")

        st.subheader("Order Confirmation")
        st.markdown(f"### `{order['order_number']}`")

        st.metric(
            "Order Total",
            f"AED {float(order['total_aed']):,.2f}"
        )

        st.write(f"Status: {order.get('status', 'PENDING')}")
        st.write(f"Payment: {order.get('payment_status', 'PENDING')}")

        if st.button("Dismiss Confirmation"):
            st.session_state.customer_last_order = None
            st.rerun()


# ---------------------------------------------------------
# CUSTOMER ORDERS AND TRACKING
# ---------------------------------------------------------

def render_customer_orders():
    st.title("Your Orders")
    st.caption("Every purchase, delivery update and support request in one place.")

    try:
        orders = get_customer_orders(st.session_state.customer_id)
    except Exception as error:
        st.error(f"Unable to retrieve your orders: {error}")
        return

    if not orders:
        st.info("You haven't placed an order yet.")
        st.button("Explore products", type="primary", on_click=navigate_customer_page, args=("Shop",))
        return

    for order in orders:
        order_number = order["order_number"]
        with st.container(border=True):
            col1, col2, col3 = st.columns([2.5, 1.2, 1.3])
            with col1:
                st.markdown(f"**{order_number}**")
                st.caption(str(order.get("created_at", "")))
            with col2:
                st.markdown(f"**{order.get('status', 'PLACED')}**")
                st.caption(order.get("payment_status", ""))
            with col3:
                st.markdown(f"**AED {float(order['total_aed']):,.2f}**")
                if st.button("View details", key=f"view_order_{order_number}", use_container_width=True):
                    st.session_state.selected_customer_order = order_number
                    st.rerun()

    selected = st.session_state.get("selected_customer_order")
    if not selected:
        return

    st.divider()
    st.subheader(f"Order details · {selected}")
    try:
        details = track_customer_order(st.session_state.customer_id, selected)
    except Exception as error:
        st.error(f"Order tracking is temporarily unavailable: {error}")
        return

    if not details:
        st.warning("This order could not be found in your account.")
        st.session_state.pop("selected_customer_order", None)
        return

    order = details.get("order", {})
    info1, info2, info3 = st.columns(3)
    info1.metric("Order status", order.get("status", "N/A"))
    info2.metric("Payment status", order.get("payment_status", "N/A"))
    info3.metric("Order total", f"AED {float(order.get('total_aed') or 0):,.2f}")
    st.caption(f"Delivery address: {order.get('shipping_address') or 'Not provided'}")
    st.markdown("**Items**")
    for item in details.get("items", []):
        st.write(
            f"- {item['product_name']} × {item['quantity']} — "
            f"AED {float(item['line_total_aed']):,.2f}"
        )

    st.markdown("**Delivery timeline**")
    events = details.get("events", [])
    if events:
        for event in events:
            st.write(f"• **{event['status']}** — {event.get('note') or 'Status updated'} · {event.get('created_at', '')}")
    else:
        st.caption("No delivery updates have been recorded yet.")

    with st.expander("Request a refund review"):
        st.caption("Submitting a request does not issue a refund. An authorized staff member must review it.")
        with st.form(f"refund_request_{selected}"):
            reason = st.text_area("Reason for your request", placeholder="Tell us what happened...")
            submit_refund = st.form_submit_button("Submit refund request")
        if submit_refund:
            if len(reason.strip()) < 5:
                st.error("Please provide a little more detail.")
            else:
                try:
                    result = create_refund_request(
                        st.session_state.customer_id,
                        selected,
                        reason.strip(),
                    )
                    st.success("Your refund review request has been submitted for staff review.")
                except ValueError as error:
                    st.warning(str(error))
                except Exception:
                    st.error("Unable to submit the request right now. Please try again.")

    if st.button("Close order details"):
        st.session_state.pop("selected_customer_order", None)
        st.rerun()

def render_customer_profile():
    st.title("Your Profile")
    st.caption("Keep your contact details up to date.")

    try:
        profile = get_customer_profile(st.session_state.customer_id)
    except Exception as error:
        st.error(f"Unable to load your profile: {error}")
        return

    if not profile:
        st.warning("Your customer profile is unavailable.")
        return

    with st.container(border=True):
        st.markdown("### Account information")
        st.write(f"**Email:** {profile.get('email', '')}")
        st.caption("Your email address is used to sign in and cannot be changed here.")

        with st.form("update_customer_profile"):
            full_name = st.text_input("Full name", value=profile.get("full_name") or "")
            mobile = st.text_input("Mobile number", value=profile.get("mobile") or "")
            submitted = st.form_submit_button("Save changes", type="primary")

        if submitted:
            try:
                updated = update_customer_profile(
                    st.session_state.customer_id,
                    full_name,
                    mobile,
                )
                st.session_state.customer_name = updated["full_name"]
                st.session_state.customer_mobile = updated["mobile"]
                st.success("Your profile has been updated.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))
            except Exception:
                st.error("We couldn't update your profile. Please try again.")



# ---------------------------------------------------------
# AI SHOPPING ASSISTANT
# ---------------------------------------------------------

def render_customer_ai_assistant():
    st.title("Ask Sentinel AI")
    st.caption("Product discovery, comparisons and order support — powered by Sentinel AI.")

    if "customer_ai_messages" not in st.session_state:
        st.session_state.customer_ai_messages = [{
            "role": "assistant",
            "content": "Hi! I'm Sentinel AI. Tell me about the room you're designing, your preferred style or budget, and I'll help you explore our ceramic collection. I can also help with your own order updates."
        }]

    for message in st.session_state.customer_ai_messages[-16:]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    with st.form("customer_ai_prompt_form", clear_on_submit=True):
        prompt = st.text_input(
            "Message Sentinel AI",
            placeholder="e.g. Recommend durable floor tiles for a living room under AED 120..."
        )
        submitted = st.form_submit_button("Send", type="primary")

    if submitted and prompt.strip():
        from ui.ai_chat import get_ai_response, find_order_number, get_order_context

        st.session_state.customer_ai_messages.append({
            "role": "user",
            "content": prompt.strip(),
        })
        order_number = find_order_number(prompt)
        order_context = get_order_context(order_number) if order_number else ""

        with st.spinner("Sentinel AI is thinking..."):
            try:
                answer = get_ai_response(
                    st.session_state.customer_ai_messages,
                    order_context,
                )
            except Exception:
                answer = "I'm temporarily unable to reach the AI service. Please try again in a moment."

        st.session_state.customer_ai_messages.append({
            "role": "assistant",
            "content": answer,
        })
        st.rerun()

    if st.button("Clear AI conversation"):
        st.session_state.customer_ai_messages = [{
            "role": "assistant",
            "content": "Hello again! What would you like help with?"
        }]
        st.rerun()


def render_customer_portal():
    apply_store_design()

    if not st.session_state.get("customer_id"):
        render_customer_auth()
        return

    initialize_customer_state()

    page = render_customer_sidebar()

    if page == "Overview":
        render_customer_overview()

    elif page == "Shop":
        render_product_catalog()

    elif page == "My Cart":
        render_customer_cart()

    elif page == "My Orders":
        render_order_confirmation()
        render_customer_orders()

    elif page == "My Profile":
        render_customer_profile()

    elif page == "AI Assistant":
        render_customer_ai_assistant()
