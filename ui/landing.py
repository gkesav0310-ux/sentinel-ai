
import streamlit as st


def render_landing_page():

    dark_mode = st.session_state.get(
        "sentinel_dark_mode",
        True
    )

    if dark_mode:

        background = "#0b1020"
        foreground = "#f1f5f9"
        secondary = "#aab4c5"
        card_background = "#151f32"
        card_border = "#29364d"
        description = "#aab4c5"
        footer_color = "#8793a8"

    else:

        background = "#f5f3ed"
        foreground = "#17382d"
        secondary = "#52645a"
        card_background = "#ffffff"
        card_border = "#deded4"
        description = "#59685f"
        footer_color = "#78847b"

    st.markdown(
        f"""
        <style>

        .hero {{
            text-align: center;
            padding: 65px 15px 38px 15px;
        }}

        .hero-icon {{
            font-size: 55px;
            margin-bottom: 8px;
        }}

        .hero-title {{
            font-size: clamp(34px, 5vw, 52px);
            font-weight: 850;
            color: {foreground} !important;
            letter-spacing: 3px;
            margin-bottom: 8px;
        }}

        .hero-subtitle {{
            font-size: 17px;
            color: {secondary} !important;
            font-weight: 500;
        }}

        .hero-description {{
            font-size: 14px;
            color: {description} !important;
            margin-top: 18px;
        }}

        .hero-accent {{
            width: 75px;
            height: 3px;
            background: #c9a85c;
            border-radius: 5px;
            margin: 22px auto 0 auto;
        }}

        .portal-heading {{
            text-align: center;
            color: {foreground} !important;
            font-size: 21px;
            font-weight: 750;
            margin: 15px 0 25px 0;
        }}

        .portal-card {{
            background: {card_background};
            border: 1px solid {card_border};
            border-radius: 17px;
            padding: 30px 20px;
            min-height: 205px;
            text-align: center;
            transition: transform 0.2s ease,
                        border-color 0.2s ease;
        }}

        .portal-card:hover {{
            transform: translateY(-4px);
            border-color: #c9a85c;
        }}

        .portal-icon {{
            font-size: 39px;
            margin-bottom: 14px;
        }}

        .portal-title {{
            color: {foreground} !important;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 10px;
        }}

        .portal-description {{
            color: {description} !important;
            font-size: 13px;
            line-height: 1.7;
        }}

        .footer {{
            text-align: center;
            color: {footer_color} !important;
            font-size: 12px;
            margin-top: 65px;
            padding: 20px 10px;
            line-height: 1.8;
        }}

        .developer-credit {{
            color: {foreground} !important;
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 1.5px;
            margin-top: 18px;
        }}

        div.stButton > button {{
            min-height: 49px;
            border-radius: 10px;
            font-weight: 700;
            border: 1px solid #c9a85c;
            background: #244c40;
            color: #ffffff !important;
            transition: all 0.2s ease;
        }}

        div.stButton > button:hover {{
            background: #326653;
            border-color: #d8b968;
            color: #ffffff !important;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # HERO SECTION
    # -------------------------------------------------

    st.markdown(
        """
        <div class="hero">

            <div class="hero-icon">🛡️</div>

            <div class="hero-title">
                SENTINEL AI
            </div>

            <div class="hero-subtitle">
                Intelligent Commerce & Customer Support Platform
            </div>

            <div class="hero-description">
                Smart shopping. Intelligent assistance. Reliable operations.
            </div>

            <div class="hero-accent"></div>

        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # PORTAL SELECTION
    # -------------------------------------------------

    st.markdown(
        '<div class="portal-heading">Choose your destination</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3, gap="large")

    # STAFF PORTAL

    with col1:

        st.markdown(
            """
            <div class="portal-card">

                <div class="portal-icon">👨‍💼</div>

                <div class="portal-title">
                    Staff Portal
                </div>

                <div class="portal-description">
                    Manage orders, customers, inventory,
                    analytics and support investigations.
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Enter Staff Portal",
            key="landing_staff",
            use_container_width=True
        ):

            st.session_state["app_view"] = "staff"
            st.rerun()

    # CUSTOMER PORTAL

    with col2:

        st.markdown(
            """
            <div class="portal-card">

                <div class="portal-icon">🛍️</div>

                <div class="portal-title">
                    Customer Portal
                </div>

                <div class="portal-description">
                    Explore ceramic products, place orders,
                    track purchases and manage your account.
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Enter Customer Portal",
            key="landing_customer",
            use_container_width=True
        ):

            st.session_state["app_view"] = "customer"
            st.rerun()

    # AI ASSISTANT

    with col3:

        st.markdown(
            """
            <div class="portal-card">

                <div class="portal-icon">🤖</div>

                <div class="portal-title">
                    Sentinel AI
                </div>

                <div class="portal-description">
                    Ask product questions, investigate orders
                    and receive intelligent assistance.
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Start AI Chat",
            key="landing_ai",
            use_container_width=True
        ):

            st.session_state["app_view"] = "ai_chat"
            st.rerun()

    # -------------------------------------------------
    # FOOTER
    # -------------------------------------------------

    st.markdown(
        """
        <div class="footer">

            SENTINEL AI 2.0 | Intelligent Commerce Platform

            <br>

            Powered by Python · LangGraph · Groq AI · Supabase

            <div class="developer-credit">
                DEVELOPED AND DEPLOYED BY KESAV BALAJI GANESAN
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )
