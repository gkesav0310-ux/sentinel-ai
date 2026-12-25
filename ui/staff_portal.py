
import pandas as pd
import streamlit as st
from ui.risk_intelligence import render_risk_intelligence

from commerce.staff_auth import authenticate_staff
from commerce.analytics import (
    get_dashboard_analytics,
    get_recent_orders,
    get_recent_activity,
)
from commerce.staff_orders import (
    get_all_orders,
    search_order,
    update_order_status,
)
from commerce.staff_refunds import (
    get_pending_refunds,
    get_refund_details,
    review_refund,
)
from commerce.inventory import (
    get_all_inventory,
    search_inventory,
    update_stock,
)


def logout_staff():
    keys = [
        "staff_id",
        "staff_name",
        "staff_email",
        "staff_role",
        "selected_staff_order",
        "selected_refund",
    ]

    for key in keys:
        st.session_state.pop(key, None)

    st.session_state["app_view"] = "landing"
    st.rerun()


def render_overview(staff_id):
    st.subheader("Business Overview")

    analytics = get_dashboard_analytics(staff_id)

    if not analytics:
        st.info("No analytics data available yet.")
        return

    metrics = [
        ("Customers", "total_customers", "👥"),
        ("Staff Members", "total_staff", "🧑‍💼"),
        ("Total Orders", "total_orders", "📦"),
        ("Gross Paid Revenue", "total_revenue_aed", "💰"),
        ("Active Orders", "active_orders", "🚚"),
        ("Delivered Orders", "delivered_orders", "✅"),
        ("Pending Refunds", "pending_refunds", "↩️"),
        ("Approved Refunds", "approved_refunds", "✔️"),
        ("Products", "total_products", "🏺"),
        ("Low Stock Products", "low_stock_products", "⚠️"),
    ]

    for start in range(0, len(metrics), 2):
        cols = st.columns(2)

        for col, metric in zip(cols, metrics[start:start + 2]):
            label, key, emoji = metric
            value = analytics.get(key, 0)

            if key == "total_revenue_aed":
                value = f"AED {float(value):,.2f}"

            col.metric(f"{emoji} {label}", value)

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("### Recent Orders")
        orders = get_recent_orders(staff_id, limit=5)

        if orders:
            st.dataframe(
                pd.DataFrame(orders),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No orders available.")

    with right:
        st.markdown("### Recent Activity")
        activities = get_recent_activity(staff_id, limit=5)

        if activities:
            st.dataframe(
                pd.DataFrame(activities),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No recent activity.")


def render_orders(staff_id, staff_role):
    st.subheader("📦 Order Management")

    orders = get_all_orders(staff_id)

    if not orders:
        st.info("No customer orders available.")
        return

    st.markdown("### All Customer Orders")

    st.dataframe(
        pd.DataFrame(orders),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.markdown("### Search Order")

    order_number = st.text_input(
        "Enter Order Number",
        placeholder="SNT-...",
        key="staff_order_search",
    )

    if st.button("Search Order"):
        if order_number.strip():
            result = search_order(staff_id, order_number.strip())

            if result:
                st.session_state["selected_staff_order"] = result
            else:
                st.session_state.pop("selected_staff_order", None)
                st.error("Order not found.")

    selected_order = st.session_state.get("selected_staff_order")

    if selected_order:
        st.divider()
        st.markdown("### Order Details")
        st.json(selected_order)

        order_data = selected_order.get("order", {})

        st.markdown("### Update Order Status")

        allowed_statuses = [
            "CONFIRMED",
            "PROCESSING",
            "SHIPPED",
            "OUT_FOR_DELIVERY",
            "DELIVERED",
            "CANCELLED",
        ]

        current_status = order_data.get("status")

        default_index = (
            allowed_statuses.index(current_status)
            if current_status in allowed_statuses
            else 0
        )

        new_status = st.selectbox(
            "New Status",
            allowed_statuses,
            index=default_index,
        )

        note = st.text_area("Update Note")

        can_update = staff_role in ["ADMIN", "ORDER_MANAGER"]

        if st.button(
            "Update Order",
            disabled=not can_update,
        ):
            try:
                update_order_status(
                    staff_id,
                    order_data["order_number"],
                    new_status,
                    note,
                )

                st.success("Order status updated successfully!")
                st.session_state.pop("selected_staff_order", None)
                st.rerun()

            except Exception as error:
                st.error(str(error))

        if not can_update:
            st.info(
                "Only Admin and Order Managers can update order statuses."
            )


def render_refunds(staff_id, staff_role):
    st.subheader("↩️ Refund Management")

    if staff_role not in ["ADMIN", "SUPPORT_AGENT"]:
        st.warning(
            "Your role does not have permission to review refund requests."
        )
        return

    refunds = get_pending_refunds(staff_id)

    if not refunds:
        st.success("There are no pending refund requests.")
        return

    st.markdown("### Pending Refund Requests")

    st.dataframe(
        pd.DataFrame(refunds),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.markdown("### Review a Refund")

    refund_options = {
        f"Refund #{item['refund_id']}": item["refund_id"]
        for item in refunds
    }

    selected_label = st.selectbox(
        "Select Refund Request",
        list(refund_options.keys()),
    )

    refund_id = refund_options[selected_label]

    if st.button("Load Refund Details"):
        details = get_refund_details(staff_id, refund_id)

        if details:
            st.session_state["selected_refund"] = details
        else:
            st.session_state.pop("selected_refund", None)
            st.error("Unable to retrieve refund details.")

    details = st.session_state.get("selected_refund")

    if details:
        st.markdown("### Request Details")
        st.json(details)

        decision = st.radio(
            "Staff Decision",
            ["APPROVED", "REJECTED"],
            horizontal=True,
        )

        reviewer_notes = st.text_area(
            "Reviewer Notes",
            placeholder="Explain the reason for your decision...",
        )

        if st.button("Submit Refund Decision"):
            try:
                review_refund(
                    staff_id,
                    refund_id,
                    decision,
                    reviewer_notes,
                )

                st.success(
                    f"Refund request #{refund_id} marked {decision}."
                )

                st.session_state.pop("selected_refund", None)
                st.rerun()

            except Exception as error:
                st.error(str(error))

    st.info(
        "This records the staff decision only. "
        "It does not transfer money or execute a payment refund."
    )


def render_inventory(staff_id, staff_role):
    st.subheader("🏺 Inventory Management")

    if staff_role not in ["ADMIN", "ORDER_MANAGER"]:
        st.warning(
            "Only Admin and Order Managers can access inventory management."
        )
        return

    search_term = st.text_input(
        "Search Products",
        placeholder="Enter product name or SKU...",
        key="inventory_search",
    )

    if search_term.strip():
        inventory = search_inventory(staff_id, search_term.strip())
    else:
        inventory = get_all_inventory(staff_id)

    if not inventory:
        st.info("No matching inventory records found.")
        return

    st.markdown("### Product Stock Overview")

    st.dataframe(
        pd.DataFrame(inventory),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.markdown("### Update Product Stock")

    product_options = {}

    for product in inventory:
        product_id = product["id"]
        product_name = product.get(
            "product_label",
            product.get("name", f"Product {product_id}"),
        )
        sku = product.get("sku", "")

        label = f"{product_name} ({sku})" if sku else product_name
        product_options[label] = product

    selected_label = st.selectbox(
        "Select Product",
        list(product_options.keys()),
    )

    selected_product = product_options[selected_label]

    current_stock = int(selected_product.get("stock_quantity", 0))

    st.metric("Current Stock", current_stock)

    new_quantity = st.number_input(
        "New Stock Quantity",
        min_value=0,
        max_value=1000000,
        value=current_stock,
        step=1,
    )

    reason = st.text_area(
        "Reason for Stock Adjustment",
        placeholder="Explain why this stock quantity is changing...",
    )

    if st.button("Update Stock"):
        try:
            if int(new_quantity) == current_stock:
                st.warning("The new quantity is the same as current stock.")
            else:
                update_stock(
                    staff_id,
                    selected_product["id"],
                    int(new_quantity),
                    reason,
                )

                st.success("Inventory updated successfully!")
                st.rerun()

        except Exception as error:
            st.error(str(error))


def render_staff_portal():
    st.set_page_config(
        page_title="Sentinel AI | Staff Portal",
        page_icon="🛡️",
        layout="wide",
    )


    dark_mode = st.session_state.get("sentinel_dark_mode", True)

    if dark_mode:
        bg = "#0b1020"
        fg = "#e5e7eb"
        heading = "#f1f5f9"
        secondary = "#aab4c5"
        card = "#151e30"
        border = "#29364a"
        input_bg = "#111a2b"
    else:
        bg = "#f5f3ed"
        fg = "#26352d"
        heading = "#17382d"
        secondary = "#69766e"
        card = "#ffffff"
        border = "#deded4"
        input_bg = "#ffffff"

    st.markdown(
        f"""
        <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {{
            background: {bg} !important;
            color: {fg} !important;
        }}

        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {{
            color: {heading} !important;
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] label,
        [data-testid="stMain"] li {{
            color: {fg};
        }}

        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p {{
            color: {secondary} !important;
        }}

        [data-testid="stMetric"] {{
            background: {card} !important;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid {border} !important;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {{
            color: {secondary} !important;
        }}

        [data-testid="stMetricValue"] {{
            color: {heading} !important;
        }}

        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea,
        [data-testid="stMain"] [data-baseweb="select"] > div {{
            background: {input_bg} !important;
            color: {fg} !important;
            border-color: {border} !important;
        }}

        [data-testid="stMain"] [data-testid="stDataFrame"] {{
            border: 1px solid {border};
            border-radius: 10px;
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(
                180deg, #102b23, #183b30
            ) !important;
        }}

        [data-testid="stSidebar"] * {{
            color: #f7f3e9 !important;
        }}

        div.stButton > button {{
            border-radius: 9px;
            font-weight: 600;
            min-height: 40px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


    if "staff_id" not in st.session_state:
        st.title("🛡️ Sentinel AI")
        st.caption("Staff Access Portal")

        with st.form("staff_login_form"):
            email = st.text_input("Work Email")
            password = st.text_input(
                "Password",
                type="password",
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True,
            )

        if submitted:
            staff = authenticate_staff(email, password)

            if staff:
                st.session_state["staff_id"] = staff["id"]
                st.session_state["staff_name"] = staff["full_name"]
                st.session_state["staff_email"] = staff["email"]
                st.session_state["staff_role"] = staff["role"]
                st.rerun()
            else:
                st.error("Invalid credentials or inactive account.")

        if st.button("← Back to Home"):
            st.session_state["app_view"] = "landing"
            st.rerun()

        return

    staff_id = st.session_state["staff_id"]
    staff_name = st.session_state.get("staff_name", "Staff")
    staff_role = st.session_state.get("staff_role", "SUPPORT_AGENT")

    with st.sidebar:
        st.title("🛡️ SENTINEL AI")
        st.caption("Staff Command Center")
        st.divider()

        st.write(f"**{staff_name}**")
        st.caption(staff_role.replace("_", " "))
        st.divider()

        page = st.radio(
            "NAVIGATION",
            [
                "Overview",
                "Orders",
                "Refunds",
                "Inventory",
                "Risk Intelligence",
            ],
        )

        st.divider()

        if st.button("Logout", use_container_width=True):
            logout_staff()

    st.title("Staff Command Center")
    st.caption("Customer Support & Business Operations")

    if page == "Overview":
        render_overview(staff_id)

    elif page == "Orders":
        render_orders(staff_id, staff_role)

    elif page == "Refunds":
        render_refunds(staff_id, staff_role)

    elif page == "Inventory":
        render_inventory(staff_id, staff_role)

    elif page == "Risk Intelligence":
        render_risk_intelligence(staff_id, staff_role)
