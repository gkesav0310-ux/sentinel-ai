
import streamlit as st

from commerce.staff_auth import authenticate_staff


def render_staff_portal():

    st.markdown("## 👨‍💼 Staff Portal")
    st.caption("Authorized Sentinel AI operations access.")

    # AUTHENTICATED STAFF SESSION

    if st.session_state.get("staff_id"):

        st.success(
            f"Welcome, {st.session_state.get('staff_name')}!"
        )

        st.write(
            f"**Role:** {st.session_state.get('staff_role')}"
        )

        st.info(
            "Staff authentication successful. "
            "Your operations dashboard will appear here."
        )

        if st.button("Logout", key="staff_logout"):

            for key in [
                "staff_id",
                "staff_name",
                "staff_email",
                "staff_role"
            ]:
                st.session_state.pop(key, None)

            st.session_state["app_view"] = "landing"
            st.rerun()

        return

    # STAFF LOGIN

    st.subheader("Staff Login")

    with st.form("staff_login_form"):

        email = st.text_input(
            "Staff Email",
            placeholder="staff@company.com"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Secure Login",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if not email.strip() or not password:

            st.error("Please enter your email and password.")

        else:

            try:

                staff = authenticate_staff(
                    email.strip(),
                    password
                )

                if staff:

                    st.session_state["staff_id"] = staff["id"]
                    st.session_state["staff_name"] = staff["full_name"]
                    st.session_state["staff_email"] = staff["email"]
                    st.session_state["staff_role"] = staff["role"]

                    st.success("Staff authentication successful!")
                    st.rerun()

                else:

                    st.error("Invalid staff email or password.")

            except Exception as error:

                st.error(f"Login failed: {error}")

    st.divider()

    st.caption(
        "Restricted access. Staff accounts are provisioned "
        "by an authorized administrator."
    )

    if st.button("← Back to Home", key="staff_back"):

        st.session_state["app_view"] = "landing"
        st.rerun()
