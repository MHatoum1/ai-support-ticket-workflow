from __future__ import annotations

import json

import streamlit as st

from qa_client import QAClient


st.set_page_config(page_title="Support Workflow QA Client", layout="wide")
st.title("Support Workflow QA Client")
st.caption("Interactive QA client for ticket workflow API")

base_url = st.sidebar.text_input("API Base URL", value="http://127.0.0.1:8000")
client = QAClient(base_url)
if "last_ticket_id" not in st.session_state:
    st.session_state["last_ticket_id"] = ""

st.sidebar.markdown("### Actions")
action = st.sidebar.radio(
    "Choose action",
    [
        "Health check",
        "List tickets",
        "Create new ticket (full workflow)",
        "Get ticket details",
        "Get ticket classification",
        "Get ticket duplicates",
        "Get ticket response draft",
        "Index historical ticket",
    ],
)


def show_result(data: object) -> None:
    st.json(data)


def call_and_show(fn) -> None:
    try:
        result = fn()
        show_result(result)
    except Exception as exc:
        st.error(f"Request failed: {exc}")


def _default_ticket_id() -> str:
    return st.session_state.get("last_ticket_id", "")


if action == "Health check":
    st.subheader("Health check")
    if st.button("Run health check"):
        call_and_show(client.health)

elif action == "List tickets":
    st.subheader("List tickets")
    if st.button("Fetch tickets"):
        call_and_show(client.list_tickets)

elif action == "Create new ticket (full workflow)":
    st.subheader("Create new ticket")

    with st.form("create_ticket_form"):
        subject = st.text_input("Subject", value="Payment API timeout in production")
        description = st.text_area(
            "Description",
            value=(
                "Customer Name: QA User\n"
                "Account ID: ACCT-1001\n"
                "Product: Payments API\n"
                "Environment: Production\n"
                "Error Message: timeout on /v1/charges\n"
                "Steps to Reproduce: call endpoint and wait\n"
                "Timestamp: 2026-02-17T10:00:00Z"
            ),
            height=180,
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            customer_tier = st.selectbox("Customer Tier", ["Standard", "Business", "Enterprise"], index=0)
        with col2:
            environment = st.selectbox("Environment", ["Prod", "Staging", "Dev"], index=0)
        with col3:
            outage_signal = st.checkbox("Outage signal", value=False)

        col4, col5 = st.columns(2)
        with col4:
            region = st.selectbox("Region", ["NA", "EMEA", "APAC"], index=0)
        with col5:
            sla_tier = st.selectbox("SLA Tier", ["Standard", "Business", "Enterprise"], index=0)

        submitted = st.form_submit_button("Create ticket")

    if submitted:
        payload = {
            "subject": subject,
            "description": description,
            "customer_tier": customer_tier,
            "environment": environment,
            "outage_signal": outage_signal,
            "region": region,
            "sla_tier": sla_tier,
        }
        try:
            created = client.create_ticket(payload)
            st.session_state["last_ticket_id"] = created.get("ticket_id", "")
            show_result(created)
            if st.session_state["last_ticket_id"]:
                st.success(f"Created ticket: {st.session_state['last_ticket_id']}")
        except Exception as exc:
            st.error(f"Request failed: {exc}")

elif action == "Get ticket details":
    st.subheader("Get ticket details")
    ticket_id = st.text_input("Ticket ID", value=_default_ticket_id())
    if st.button("Fetch details"):
        call_and_show(lambda: client.get_ticket(ticket_id))

elif action == "Get ticket classification":
    st.subheader("Get ticket classification")
    ticket_id = st.text_input("Ticket ID", value=_default_ticket_id())
    if st.button("Fetch classification"):
        call_and_show(lambda: client.get_classification(ticket_id))

elif action == "Get ticket duplicates":
    st.subheader("Get duplicate candidates")
    ticket_id = st.text_input("Ticket ID", value=_default_ticket_id())
    if st.button("Fetch duplicates"):
        call_and_show(lambda: client.get_duplicates(ticket_id))

elif action == "Get ticket response draft":
    st.subheader("Get response draft")
    ticket_id = st.text_input("Ticket ID", value=_default_ticket_id())
    if st.button("Fetch response draft"):
        call_and_show(lambda: client.get_response(ticket_id))

elif action == "Index historical ticket":
    st.subheader("Index historical ticket")

    with st.form("index_historical_form"):
        ticket_id = st.text_input("Historical Ticket ID", value="HIST-2001")
        subject = st.text_input("Historical Subject", value="Payment API timeout")
        description = st.text_area("Historical Description", value="Prod timeout on /v1/charges for some users")
        submitted = st.form_submit_button("Index ticket")

    if submitted:
        payload = [{"ticket_id": ticket_id, "subject": subject, "description": description}]
        call_and_show(lambda: client.index_historical(payload))

st.divider()
st.caption("Tip: Start API first with '.\\run.ps1 -Task api' then use this app.")
