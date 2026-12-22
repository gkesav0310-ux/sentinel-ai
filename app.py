
import os
import uuid
import streamlit as st

# Load deployment secrets before importing Sentinel modules
try:
    for secret_name in ("GROQ_API_KEY", "DATABASE_URL"):
        if secret_name in st.secrets:
            os.environ[secret_name] = st.secrets[secret_name]
except Exception:
    pass

from agent.service import start_interaction, resume_interaction
from agent.memory import initialize_memory
from agent.memory import (
    get_all_interactions,
    analyze_customer_risk
)



# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Sentinel AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_memory()


# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1020;
        color: #e5e7eb;
    }

    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263247;
    }

    .sentinel-title {
        font-size: 36px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 0;
    }

    .sentinel-subtitle {
        font-size: 14px;
        color: #9ca3af;
        margin-top: 4px;
    }

    .metric-card {
        background: #151f32;
        border: 1px solid #29364d;
        border-radius: 12px;
        padding: 18px;
        text-align: center;
    }

    .metric-label {
        color: #9ca3af;
        font-size: 13px;
    }

    .metric-value {
        color: #ffffff;
        font-size: 30px;
        font-weight: 800;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }

    div[data-testid="stMetric"] {
        background: #151f32;
        border: 1px solid #29364d;
        padding: 15px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "interaction_id": None,
    "complaint": "",
    "workflow_result": None,
    "interrupt_data": None,
    "awaiting_approval": False,
    "workflow_started": False,
    "complaint_input": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🛡️ SENTINEL AI")
    st.caption("Customer Support Intelligence")

    st.divider()

    page = st.radio(
    "NAVIGATION",
    [
        "Overview",
        "Analytics",
        "Risk Intelligence",
        "New Investigation",
        "Customer History"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### System Status")

    st.success("AI Engine Connected")

    st.success("Customer Memory Active")

    st.success("Human Review Enabled")

    st.divider()

    st.caption("Sentinel AI | Version 1.0")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<p class="sentinel-title">🛡️ SENTINEL AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sentinel-subtitle">'
    'Intelligent Customer Support & Investigation System'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# LOAD CUSTOMER HISTORY
# --------------------------------------------------

interactions = get_all_interactions()

total_interactions = len(interactions)

approved_count = sum(
    1 for item in interactions
    if str(item[5]).upper() == "APPROVE"
)

rejected_count = sum(
    1 for item in interactions
    if str(item[5]).upper() == "REJECT"
)

pending_count = sum(
    1 for item in interactions
    if str(item[5]).upper() == "PENDING"
)


# --------------------------------------------------
# ANALYTICS CALCULATIONS
# --------------------------------------------------

from collections import Counter
from datetime import datetime

decision_counts = Counter()
category_counts = Counter()
daily_counts = Counter()
customer_counts = Counter()

for item in interactions:

    interaction_id, order_id, customer, complaint, category, decision, created_at = item

    decision_counts[str(decision).upper()] += 1

    category_counts[str(category).upper()] += 1

    customer_counts[str(order_id)] += 1

    try:
        date_value = datetime.fromisoformat(created_at).strftime("%Y-%m-%d")
        daily_counts[date_value] += 1
    except (ValueError, TypeError):
        pass

repeat_orders = sum(
    1 for count in customer_counts.values()
    if count > 1
)


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.header("📊 Command Center")

    st.caption("Overview of Sentinel's customer support operations.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Interactions", total_interactions)
    col2.metric("Approved", approved_count)
    col3.metric("Rejected", rejected_count)
    col4.metric("Pending Records", pending_count)

    st.divider()

    st.subheader("📌 Recent Interactions")

    if interactions:

        recent = interactions[:10]

        recent_data = []

        for item in recent:
            recent_data.append({
                "Interaction ID": item[0] or "N/A",
                "Order ID": item[1],
                "Customer": item[2],
                "Category": item[4],
                "Decision": item[5],
                "Date": item[6]
            })

        st.dataframe(
            recent_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No customer interactions have been recorded yet.")

    st.divider()

    st.subheader("⚡ Quick Actions")

    if st.button("➕ Start New Investigation", type="primary"):

        st.session_state.interaction_id = None
        st.session_state.workflow_result = None
        st.session_state.interrupt_data = None
        st.session_state.awaiting_approval = False
        st.session_state.workflow_started = False
        st.session_state.complaint_input = ""

        st.session_state.navigate_to_investigation = True
        st.rerun()


# --------------------------------------------------

# --------------------------------------------------
# ANALYTICS PAGE
# --------------------------------------------------

elif page == "Analytics":

    st.header("📈 Sentinel Analytics Center")

    st.caption(
        "Operational insights and customer support performance."
    )

    st.divider()

    # KEY METRICS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Interactions", total_interactions)
    col2.metric("Approved", approved_count)
    col3.metric("Rejected", rejected_count)
    col4.metric("Repeat Orders", repeat_orders)

    st.divider()

    # DECISION DISTRIBUTION

    st.subheader("⚖️ Human Decision Distribution")

    decision_data = {
        "Decision": list(decision_counts.keys()),
        "Interactions": list(decision_counts.values())
    }

    if decision_data["Decision"]:
        import pandas as pd
        decision_df = pd.DataFrame(decision_data)
        st.bar_chart(
            decision_df.set_index("Decision"),
            use_container_width=True
        )
    else:
        st.info("No decision data available.")

    st.divider()

    # COMPLAINT CATEGORY DISTRIBUTION

    st.subheader("📂 Complaint Category Distribution")

    category_data = {
        "Category": list(category_counts.keys()),
        "Interactions": list(category_counts.values())
    }

    if category_data["Category"]:
        category_df = pd.DataFrame(category_data)
        st.bar_chart(
            category_df.set_index("Category"),
            use_container_width=True
        )
    else:
        st.info("No complaint categories available.")

    st.divider()

    # DAILY INTERACTION TREND

    st.subheader("📅 Daily Interaction Trend")

    if daily_counts:
        trend_df = pd.DataFrame(
            [
                {"Date": date, "Interactions": count}
                for date, count in sorted(daily_counts.items())
            ]
        )
        st.line_chart(
            trend_df.set_index("Date"),
            use_container_width=True
        )
    else:
        st.info("No daily interaction data available.")

    st.divider()

    # REPEAT CUSTOMER ANALYSIS

    st.subheader("🔁 Repeat Order Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Orders with Multiple Interactions", repeat_orders)

    with col2:
        st.metric("Unique Orders", len(customer_counts))

    st.caption(
        "Repeat orders are identified using multiple historical "
        "interactions associated with the same order ID. "
        "This does not necessarily represent unique customers."
    )

    # SENTINEL PERFORMANCE INSIGHTS

    st.divider()

    st.subheader("🧠 Sentinel Performance Insights")

    decided_count = approved_count + rejected_count

    approval_rate = (
        (approved_count / decided_count) * 100
        if decided_count > 0 else 0
    )

    rejection_rate = (
        (rejected_count / decided_count) * 100
        if decided_count > 0 else 0
    )

    repeat_order_percentage = (
        (repeat_orders / len(customer_counts)) * 100
        if customer_counts else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Approval Rate", f"{approval_rate:.1f}%")
    col2.metric("Rejection Rate", f"{rejection_rate:.1f}%")
    col3.metric("Repeat Order Rate", f"{repeat_order_percentage:.1f}%")

    # AUTOMATIC INSIGHTS

    st.markdown("### 🔍 Operational Intelligence")

    if category_counts:
        most_common_category = category_counts.most_common(1)[0]

        st.info(
            f"Most common complaint: **{most_common_category[0]}** "
            f"({most_common_category[1]} interactions)."
        )

    if repeat_orders > 0:
        st.warning(
            f"{repeat_orders} order(s) have multiple recorded interactions. "
            "These may need additional attention."
        )
    else:
        st.success("No repeat orders detected in the recorded history.")

    if decided_count > 0:
        st.write(
            f"Sentinel has recorded {decided_count} human decisions, "
            f"with an approval rate of {approval_rate:.1f}%."
        )
    else:
        st.info("Human decision insights will appear after decisions are recorded.")


# --------------------------------------------------
# RISK INTELLIGENCE PAGE
# --------------------------------------------------

elif page == "Risk Intelligence":

    st.header("🛡️ Customer Risk Intelligence")

    st.caption(
        "Historical interaction patterns and operational review priorities."
    )

    st.divider()

    if interactions:

        risk_results = []

        # Get unique order IDs
        unique_order_ids = list(dict.fromkeys(
            str(item[1]) for item in interactions
            if item[1] and str(item[1]).strip()
        ))

        for order_id in unique_order_ids:

            risk_data = analyze_customer_risk(order_id)

            risk_results.append(risk_data)

        # RISK SUMMARY

        high_risk = sum(
            1 for item in risk_results
            if item["risk_level"] == "HIGH"
        )

        medium_risk = sum(
            1 for item in risk_results
            if item["risk_level"] == "MEDIUM"
        )

        low_risk = sum(
            1 for item in risk_results
            if item["risk_level"] == "LOW"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("🔴 High Risk", high_risk)
        col2.metric("🟡 Medium Risk", medium_risk)
        col3.metric("🟢 Low Risk", low_risk)

        st.divider()

        # RISK TABLE

        st.subheader("📊 Order Risk Overview")

        import pandas as pd

        risk_df = pd.DataFrame([
            {
                "Order ID": item["order_id"],
                "Risk Level": item["risk_level"],
                "Risk Score": item["risk_score"],
                "Interactions": item["total_interactions"],
                "Refund Requests": item["refund_requests"],
                "Rejected Refunds": item["rejected_refunds"]
            }
            for item in risk_results
        ])

        risk_df = risk_df.sort_values(
            by="Risk Score",
            ascending=False
        )

        st.dataframe(
            risk_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # DETAILED RISK INVESTIGATION

        st.subheader("🔍 Investigate Order Risk")

        selected_order = st.selectbox(
            "Select an order",
            [item["order_id"] for item in risk_results]
        )

        selected_risk = next(
            item for item in risk_results
            if item["order_id"] == selected_order
        )

        st.metric(
            "Risk Score",
            f"{selected_risk['risk_score']}/100",
            delta=selected_risk["risk_level"]
        )

        st.write("**Risk Factors:**")

        if selected_risk["risk_factors"]:

            for factor in selected_risk["risk_factors"]:
                st.warning(factor)

        else:
            st.success("No elevated risk indicators detected.")

    else:

        st.info(
            "No customer interaction history is available yet."
        )



# --------------------------------------------------
# NEW INVESTIGATION PAGE
# --------------------------------------------------

elif page == "New Investigation":

    st.header("📩 New Customer Investigation")

    st.caption("Submit a complaint for AI-powered investigation.")

    if st.session_state.awaiting_approval:

        st.warning(
            "A human decision is currently pending. "
            "Complete the review before starting another investigation."
        )

    complaint = st.text_area(
        "Customer Complaint",
        height=150,
        key="complaint_input",
        placeholder=(
            "Example: My order ORD-1001 was delayed "
            "and I want a refund."
        ),
        disabled=st.session_state.awaiting_approval
    )

    if st.button(
        "🚀 Analyze Complaint",
        type="primary",
        disabled=st.session_state.awaiting_approval
    ):

        if not complaint.strip():

            st.warning("Please enter a customer complaint.")

        else:

            interaction_id = str(uuid.uuid4())

            st.session_state.interaction_id = interaction_id
            st.session_state.complaint = complaint.strip()

            with st.spinner("Sentinel AI is investigating..."):

                try:

                    response = start_interaction(
                        complaint=complaint.strip(),
                        interaction_id=interaction_id
                    )

                    st.session_state.workflow_result = response["result"]

                    st.session_state.interrupt_data = response["interrupt_data"]

                    st.session_state.awaiting_approval = response["awaiting_approval"]

                    st.session_state.workflow_started = True

                except Exception as e:

                    st.error(f"Investigation failed: {e}")

            st.rerun()


    # --------------------------------------------------
    # INVESTIGATION RESULTS
    # --------------------------------------------------

    if st.session_state.workflow_started:

        result = st.session_state.workflow_result

        st.divider()

        st.subheader("📊 Investigation Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Complaint Category",
            result.get("category", "Unknown")
        )

        col2.metric(
            "Order ID",
            result.get("order_id") or "Not identified"
        )

        col3.metric(
            "Workflow Status",
            "Awaiting Review" if st.session_state.awaiting_approval
            else "Completed"
        )

        st.markdown("### 🚚 Delivery Investigation")

        delivery_report = result.get("delivery_report", "")

        if delivery_report:
            st.write(delivery_report)
        else:
            st.info("No delivery investigation was required.")

        # HUMAN APPROVAL

        if st.session_state.awaiting_approval:

            interrupt_data = st.session_state.interrupt_data

            st.divider()

            st.header("⚖️ Human Approval Required")

            st.warning(
                interrupt_data.get(
                    "message",
                    "A human decision is required."
                )
            )

            st.markdown("### Refund Recommendation")

            st.write(
                interrupt_data.get(
                    "refund_recommendation",
                    "No recommendation available."
                )
            )

            st.info(
                "Sentinel AI provides recommendations only. "
                "The final decision belongs to the human reviewer."
            )

            approve_col, reject_col = st.columns(2)

            with approve_col:

                if st.button(
                    "✅ APPROVE",
                    type="primary",
                    use_container_width=True
                ):

                    try:

                        with st.spinner("Resuming investigation..."):

                            final_result = resume_interaction(
                                decision="APPROVE",
                                complaint=st.session_state.complaint,
                                interaction_id=st.session_state.interaction_id
                            )

                        st.session_state.workflow_result = final_result
                        st.session_state.awaiting_approval = False
                        st.session_state.interrupt_data = None

                        st.rerun()

                    except Exception as e:

                        st.error(f"Approval failed: {e}")

            with reject_col:

                if st.button(
                    "❌ REJECT",
                    type="secondary",
                    use_container_width=True
                ):

                    try:

                        with st.spinner("Resuming investigation..."):

                            final_result = resume_interaction(
                                decision="REJECT",
                                complaint=st.session_state.complaint,
                                interaction_id=st.session_state.interaction_id
                            )

                        st.session_state.workflow_result = final_result
                        st.session_state.awaiting_approval = False
                        st.session_state.interrupt_data = None

                        st.rerun()

                    except Exception as e:

                        st.error(f"Rejection failed: {e}")

        # FINAL REPORT

        else:

            st.divider()

            st.header("📋 Final Investigation Report")

            decision = result.get(
                "human_decision",
                "NOT_REQUIRED"
            )

            if decision == "APPROVE":

                st.success("Human Decision: APPROVED")

            elif decision == "REJECT":

                st.error("Human Decision: REJECTED")

            else:

                st.info(f"Human Decision: {decision}")

            st.markdown("### AI Analysis")

            st.markdown(
                result.get(
                    "analysis",
                    "No analysis generated."
                )
            )

            st.caption(
                f"Interaction ID: {st.session_state.interaction_id}"
            )

            st.divider()

            if st.button("➕ Start Another Investigation"):

                st.session_state.interaction_id = None
                st.session_state.complaint = ""
                st.session_state.workflow_result = None
                st.session_state.interrupt_data = None
                st.session_state.awaiting_approval = False
                st.session_state.workflow_started = False
                st.session_state.complaint_input = ""

                st.rerun()


# --------------------------------------------------
# CUSTOMER HISTORY PAGE
# --------------------------------------------------

elif page == "Customer History":

    st.header("📚 Customer Interaction History")

    st.caption(
        "Search and inspect historical customer interactions."
    )

    search_term = st.text_input(
        "🔎 Search",
        placeholder="Search by order ID, customer, category or complaint..."
    )

    decision_filter = st.selectbox(
        "Filter by Human Decision",
        [
            "All",
            "APPROVE",
            "REJECT",
            "PENDING",
            "NOT_REQUIRED"
        ]
    )

    filtered = []

    for item in interactions:

        interaction_id, order_id, customer, complaint_text, category, decision, created_at = item

        searchable_text = " ".join([
            str(interaction_id or ""),
            str(order_id or ""),
            str(customer or ""),
            str(complaint_text or ""),
            str(category or ""),
            str(decision or "")
        ]).lower()

        if search_term.lower() not in searchable_text:
            continue

        if decision_filter != "All":

            if str(decision).upper() != decision_filter:
                continue

        filtered.append(item)

    st.divider()

    st.write(f"**{len(filtered)} interaction(s) found**")

    if filtered:

        history_data = []

        for item in filtered:

            history_data.append({
                "Interaction ID": item[0] or "N/A",
                "Order ID": item[1],
                "Customer": item[2],
                "Category": item[4],
                "Human Decision": item[5],
                "Created At": item[6]
            })

        st.dataframe(
            history_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("🔍 Interaction Details")

        selected_index = st.selectbox(
            "Select an interaction",
            range(len(filtered)),
            format_func=lambda i: (
                f"{filtered[i][1]} | "
                f"{filtered[i][2]} | "
                f"{filtered[i][5]} | "
                f"{filtered[i][6]}"
            )
        )

        selected = filtered[selected_index]

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Interaction ID**")
            st.code(selected[0] or "N/A")

            st.markdown("**Order ID**")
            st.write(selected[1])

            st.markdown("**Customer**")
            st.write(selected[2])

        with col2:

            st.markdown("**Category**")
            st.write(selected[4])

            st.markdown("**Human Decision**")
            st.write(selected[5])

            st.markdown("**Created At**")
            st.write(selected[6])

        st.markdown("### Customer Complaint")

        st.write(selected[3])

    else:

        st.info("No matching customer interactions found.")

    st.divider()

    st.caption(
        "Historical decisions are records only. "
        "They do not automatically determine future decisions."
    )
