
import streamlit as st


def render_landing_page():

    st.markdown("""
    <style>
        .hero {
            text-align: center;
            padding: 65px 15px 35px 15px;
        }

        .hero-icon {
            font-size: 55px;
        }

        .hero-title {
            font-size: 48px;
            font-weight: 850;
            color: #ffffff;
            letter-spacing: 2px;
            margin-bottom: 5px;
        }

        .hero-subtitle {
            font-size: 17px;
            color: #9ca3af;
        }

        .hero-description {
            font-size: 14px;
            color: #64748b;
            margin-top: 18px;
        }

        .portal-heading {
            text-align: center;
            color: #e5e7eb;
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 22px;
        }

        .portal-card {
            background: #151f32;
            border: 1px solid #29364d;
            border-radius: 16px;
            padding: 28px 20px;
            min-height: 190px;
            text-align: center;
        }

        .portal-icon {
            font-size: 36px;
            margin-bottom: 12px;
        }

        .portal-title {
            color: #ffffff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 9px;
        }

        .portal-description {
            color: #9ca3af;
            font-size: 13px;
            line-height: 1.6;
        }

        .footer {
            text-align: center;
            color: #64748b;
            font-size: 12px;
            margin-top: 65px;
            padding-bottom: 20px;
        }

        div.stButton > button {
            min-height: 48px;
            border-radius: 9px;
            font-weight: 700;
            border: 1px solid #334155;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero">
        <div class="hero-icon">🛡️</div>
        <div class="hero-title">SENTINEL AI</div>
        <div class="hero-subtitle">
            Intelligent Commerce & Customer Support Platform
        </div>
        <div class="hero-description">
            Smart shopping. Intelligent assistance. Reliable operations.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="portal-heading">Choose your destination</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:

        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">👨‍💼</div>
            <div class="portal-title">Staff Login</div>
            <div class="portal-description">
                Manage orders, customers, inventory,
                analytics and support investigations.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Enter Staff Portal", key="landing_staff",
                     use_container_width=True):
            st.session_state["app_view"] = "staff"
            st.rerun()

    with col2:

        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">🛍️</div>
            <div class="portal-title">Customer Login</div>
            <div class="portal-description">
                Explore ceramic products, place orders,
                track purchases and manage your account.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Enter Customer Portal", key="landing_customer",
                     use_container_width=True):
            st.session_state["app_view"] = "customer"
            st.rerun()

    with col3:

        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">🤖</div>
            <div class="portal-title">Chat with AI</div>
            <div class="portal-description">
                Ask product questions and receive
                intelligent assistance from Sentinel AI.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start AI Chat", key="landing_ai",
                     use_container_width=True):
            st.session_state["app_view"] = "ai_chat"
            st.rerun()

    st.markdown("""
    <div class="footer">
        SENTINEL AI 2.0 | Intelligent Commerce Platform
        <br><br>
        Powered by Python · LangGraph · Groq AI · Supabase
    </div>
    """, unsafe_allow_html=True)
