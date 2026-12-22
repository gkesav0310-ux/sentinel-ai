
import streamlit as st

from commerce.auth import (
    register_customer,
    authenticate_customer
)


def render_customer_portal():

    st.markdown("## 🛍️ Customer Portal")
    st.caption("Access your Sentinel AI shopping account.")

    if st.session_state.get("customer_id"):

        st.success(
            f"Welcome, {st.session_state.get('customer_name')}!"
        )

        if st.button("Logout", key="customer_logout"):
            st.session_state.pop("customer_id", None)
            st.session_state.pop("customer_name", None)
            st.session_state["app_view"] = "landing"
            st.rerun()

        return

    login_tab, register_tab = st.tabs(
        ["Customer Login", "Create Account"]
    )

    with login_tab:

        st.subheader("Welcome Back")

        with st.form("customer_login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="you@example.com"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submitted:

            if not email.strip() or not password:
                st.error("Please enter your email and password.")

            else:

                try:
                    customer = authenticate_customer(
                        email.strip(),
                        password
                    )

                    if customer:

                        st.session_state["customer_id"] = customer["id"]
                        st.session_state["customer_name"] = customer["full_name"]
                        st.session_state["customer_email"] = customer["email"]

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

                except Exception as error:
                    st.error(f"Login failed: {error}")

    with register_tab:

        st.subheader("Create Your Account")

        with st.form("customer_registration_form"):

            full_name = st.text_input("Full Name")

            email = st.text_input(
                "Email Address",
                placeholder="you@example.com",
                key="register_email"
            )

            mobile = st.text_input(
                "Mobile Number",
                placeholder="05XXXXXXXX"
            )

            password = st.text_input(
                "Create Password",
                type="password",
                key="register_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if submitted:

            if not all([
                full_name.strip(),
                email.strip(),
                mobile.strip(),
                password,
                confirm_password
            ]):
                st.error("Please complete all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            else:

                try:
                    customer = register_customer(
                        full_name=full_name.strip(),
                        email=email.strip(),
                        mobile=mobile.strip(),
                        password=password
                    )

                    if customer:

                        st.success(
                            "Account created successfully! "
                            "You can now log in."
                        )

                    else:
                        st.error("Registration could not be completed.")

                except Exception as error:
                    st.error(f"Registration failed: {error}")

    st.divider()

    if st.button("← Back to Home", key="customer_back"):
        st.session_state["app_view"] = "landing"
        st.rerun()
