
import os
import streamlit as st

# Load deployment secrets before application imports
try:
    for secret_name in (
        "GROQ_API_KEY",
        "DATABASE_URL",
        "ADMIN_NAME",
        "ADMIN_EMAIL",
        "ADMIN_PASSWORD",
    ):
        if secret_name in st.secrets:
            os.environ[secret_name] = st.secrets[secret_name]
except Exception:
    pass

from commerce.db import initialize_commerce_database
from commerce.staff_auth import bootstrap_admin
from ui.landing import render_landing_page
from ui.customer_portal import render_customer_portal
from ui.staff_portal import render_staff_portal
from ui.ai_chat import render_ai_chat


st.set_page_config(
    page_title="Sentinel AI | Ceramic Commerce",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


@st.cache_resource(show_spinner="Initializing Sentinel AI...")
def initialize_application():
    initialize_commerce_database()

    # Optional first-admin bootstrap for fresh deployments.
    # Existing administrators are never overwritten.
    admin_name = os.getenv("ADMIN_NAME")
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if admin_name and admin_email and admin_password:
        bootstrap_admin(admin_name, admin_email, admin_password)

    return True


try:
    initialize_application()
except Exception:
    st.error(
        "Sentinel AI could not initialize its database. "
        "Please check the application configuration."
    )
    st.stop()


if "app_view" not in st.session_state:
    st.session_state["app_view"] = "landing"


# ---------------------------------------------------------
# GLOBAL THEME SETTINGS
# ---------------------------------------------------------

if "sentinel_dark_mode" not in st.session_state:
    st.session_state.sentinel_dark_mode = True

theme_col1, theme_col2 = st.columns([8, 2])

with theme_col2:
    st.toggle(
        "Dark mode",
        key="sentinel_dark_mode"
    )

dark_mode = st.session_state.sentinel_dark_mode

if dark_mode:
    background = "#0b1020"
    foreground = "#e5e7eb"
    secondary = "#aab4c5"
    card_background = "#151e30"
    border_color = "#29364a"
else:
    background = "#f5f3ed"
    foreground = "#202820"
    secondary = "#59665d"
    card_background = "#ffffff"
    border_color = "#deded4"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {background};
        color: {foreground};
    }}

    [data-testid="stAppViewContainer"] {{
        background-color: {background};
    }}

    [data-testid="stHeader"] {{
        background-color: {background};
    }}

    .stApp, .stApp p, .stApp label,
    .stApp h1, .stApp h2, .stApp h3,
    .stApp h4, .stApp h5, .stApp h6 {{
        color: {foreground};
    }}

    .stCaption, small {{
        color: {secondary};
    }}

    [data-testid="stMetric"] {{
        background: {card_background};
        border: 1px solid {border_color};
        border-radius: 12px;
        padding: 12px;
    }}

    div.stButton > button {{
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }}

    #MainMenu, footer {{
        visibility: hidden;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


view = st.session_state.get("app_view", "landing")

if view == "customer":

    if st.session_state.get("staff_id"):
        st.session_state["app_view"] = "staff"
        st.rerun()

    render_customer_portal()

elif view == "staff":

    if st.session_state.get("customer_id"):
        st.session_state["app_view"] = "customer"
        st.rerun()

    render_staff_portal()

elif view == "ai_chat":

    render_ai_chat()

else:

    render_landing_page()
