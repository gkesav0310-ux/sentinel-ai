import uuid

import streamlit as st


def _get_investigation_service():
    """Load the existing LangGraph service only when needed."""
    from agent.service import start_interaction, resume_interaction

    return start_interaction, resume_interaction


def _show_investigation_result(result):
    """Display the completed investigation report."""

    st.subheader("Investigation Report")

    if result.get("category"):
        st.write(f"**Complaint Category:** {result['category']}")

    if result.get("order_id"):
        st.write(f"**Order ID:** {result['order_id']}")

    if result.get("status"):
        st.write(f"**Workflow Status:** {result['status']}")

    if result.get("analysis"):
        st.markdown(result["analysis"])

    if result.get("delivery_report"):
        st.markdown("### Delivery Investigation")
        st.markdown(result["delivery_report"])

    if result.get("refund_recommendation"):
        st.markdown("### Refund Recommendation")
        st.markdown(result["refund_recommendation"])

    decision = result.get("human_decision", "NOT_REQUIRED")
    st.write(f"**Human Decision:** {decision}")

    st.info(
        "Sentinel AI provides investigation support only. "
        "It does not transfer money or process actual refunds."
    )


def render_risk_intelligence(staff_id, staff_role):
    """Render the staff-only Sentinel Risk Intelligence interface."""

    st.title("Risk Intelligence")
    st.caption(
        "AI-powered complaint investigation with staff-controlled decisions."
    )

    if not staff_id:
        st.error("Staff authentication is required.")
        return

    if staff_role not in {"ADMIN", "SUPPORT_AGENT", "ORDER_MANAGER"}:
        st.error("You do not have permission to access Risk Intelligence.")
        return

    if "active_risk_investigation" not in st.session_state:
        st.session_state.active_risk_investigation = None

    if "last_risk_result" not in st.session_state:
        st.session_state.last_risk_result = None

    active = st.session_state.active_risk_investigation

    st.markdown("---")

    if active:
        st.subheader("Pending Human Review")

        st.write(f"**Investigation ID:** `{active['interaction_id']}`")
        st.write(f"**Complaint:** {active['complaint']}")

        interrupt_data = active.get("interrupt_data", {})

        if interrupt_data.get("message"):
            st.warning(interrupt_data["message"])

        recommendation = interrupt_data.get("refund_recommendation")

        if recommendation:
            st.markdown("### Sentinel Recommendation")
            st.markdown(recommendation)

        st.warning(
            "Review the recommendation before deciding. "
            "Your decision will be recorded in the investigation workflow."
        )

        col1, col2 = st.columns(2)

        with col1:
            approve = st.button(
                "Approve",
                key="risk_approve",
                use_container_width=True
            )

        with col2:
            reject = st.button(
                "Reject",
                key="risk_reject",
                use_container_width=True
            )

        if approve or reject:
            decision = "APPROVE" if approve else "REJECT"

            try:
                with st.spinner("Resuming investigation..."):
                    _, resume_interaction = _get_investigation_service()

                    result = resume_interaction(
                        decision=decision,
                        complaint=active["complaint"],
                        interaction_id=active["interaction_id"]
                    )

                st.session_state.last_risk_result = result
                st.session_state.active_risk_investigation = None

                st.success(f"Human decision recorded: {decision}")
                st.rerun()

            except Exception as error:
                st.error(f"Could not resume investigation: {error}")

        st.markdown("---")

    else:
        st.subheader("New Investigation")

        with st.form("risk_investigation_form"):
            complaint = st.text_area(
                "Customer Complaint",
                placeholder=(
                    "Example: My order ORD-1001 has not arrived "
                    "and I would like a refund."
                ),
                height=150
            )

            submitted = st.form_submit_button(
                "Start AI Investigation",
                use_container_width=True
            )

        if submitted:
            complaint = complaint.strip()

            if len(complaint) < 10:
                st.error("Please enter a complaint with at least 10 characters.")

            else:
                interaction_id = str(uuid.uuid4())

                try:
                    with st.spinner(
                        "Sentinel AI is investigating the complaint..."
                    ):
                        start_interaction, _ = _get_investigation_service()

                        response = start_interaction(
                            complaint=complaint,
                            interaction_id=interaction_id
                        )

                    if response.get("awaiting_approval"):
                        st.session_state.active_risk_investigation = {
                            "interaction_id": interaction_id,
                            "complaint": complaint,
                            "interrupt_data": response.get(
                                "interrupt_data", {}
                            )
                        }

                        st.success(
                            "Investigation completed its initial analysis. "
                            "Human review is required."
                        )

                    else:
                        st.session_state.last_risk_result = response.get(
                            "result", {}
                        )

                        st.success("Investigation completed.")

                    st.rerun()

                except Exception as error:
                    st.error(f"Investigation failed: {error}")

    last_result = st.session_state.last_risk_result

    if last_result:
        st.markdown("---")
        _show_investigation_result(last_result)

        if st.button(
            "Clear Investigation Result",
            key="clear_risk_result"
        ):
            st.session_state.last_risk_result = None
            st.rerun()