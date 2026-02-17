from fastapi.testclient import TestClient
from uuid import uuid4

from api.app import app


client = TestClient(app)


def test_health_endpoint() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_classify_and_override_flow() -> None:
    classify_resp = client.post(
        "/classify",
        json={
            "ticket_id": "T-100",
            "subject": "Production outage",
            "description": "Service is down and users are blocked",
            "customer_tier": "Enterprise",
            "environment": "Prod",
            "outage_signal": True,
        },
    )
    assert classify_resp.status_code == 200
    body = classify_resp.json()
    assert body["severity"] == "Critical"

    override_resp = client.post(
        "/override",
        json={
            "ticket_id": "T-100",
            "category": "Technical Issue",
            "severity": "High",
            "reason": "False outage alarm, partial degradation only",
            "actor": "agent_1",
        },
    )
    assert override_resp.status_code == 200
    override_body = override_resp.json()
    assert override_body["severity"] == "High"
    assert override_body["severity_confidence"] == 1.0

    audit_resp = client.get("/overrides")
    assert audit_resp.status_code == 200
    assert audit_resp.json()["count"] >= 1


def test_override_returns_404_if_ticket_not_classified() -> None:
    resp = client.post(
        "/override",
        json={
            "ticket_id": "MISSING-1",
            "category": "Billing",
            "reason": "manual correction",
        },
    )
    assert resp.status_code == 404


def test_workflow_process_includes_duplicates_and_routing() -> None:
    index_resp = client.post(
        "/workflow/index-historical",
        json=[
            {
                "ticket_id": "H-500",
                "subject": "Payment API timeout",
                "description": "Prod timeout on charge endpoint",
            }
        ],
    )
    assert index_resp.status_code == 200
    assert index_resp.json()["indexed"] == 1

    process_resp = client.post(
        "/workflow/process",
        json={
            "subject": "Payment API timeout in production",
            "description": (
                "Customer Name: Sam\n"
                "Account ID: ACCT-5001\n"
                "Product: Payments API\n"
                "Environment: Production\n"
                "Error Message: timeout on /v1/charges\n"
                "Steps to Reproduce: call endpoint and wait\n"
                "Timestamp: 2026-02-17T10:00:00Z"
            ),
            "customer_tier": "Enterprise",
            "environment": "Prod",
            "outage_signal": False,
            "region": "NA",
            "sla_tier": "Enterprise",
        },
    )
    assert process_resp.status_code == 200

    body = process_resp.json()
    assert body["ticket_id"].startswith("TKT-")
    assert body["trace_id"]
    assert body["classification"]["category"]
    assert isinstance(body["duplicates"], list)
    assert len(body["duplicates"]) >= 1
    first_dup = body["duplicates"][0]
    assert "details" in first_dup
    assert isinstance(first_dup["details"], dict)
    assert body["response_draft"]["draft_text"]
    assert body["routing"]["assigned_team"]


def test_ticket_endpoints_for_qa_flow() -> None:
    ticket_payload = {
        "subject": "API timeout for billing service",
        "description": (
            "Customer Name: QA User\n"
            "Account ID: ACCT-7001\n"
            "Product: Billing API\n"
            "Environment: Production\n"
            "Error Message: timeout\n"
            "Steps to Reproduce: invoke endpoint\n"
            "Timestamp: 2026-02-17T15:00:00Z"
        ),
        "customer_tier": "Business",
        "environment": "Prod",
        "outage_signal": False,
        "region": "EMEA",
        "sla_tier": "Business",
    }

    create_resp = client.post("/tickets", json=ticket_payload)
    assert create_resp.status_code == 200
    ticket_id = create_resp.json()["ticket_id"]
    assert ticket_id.startswith("TKT-")

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    assert list_resp.json()["count"] >= 1

    get_resp = client.get(f"/tickets/{ticket_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["ticket_id"] == ticket_id

    cls_resp = client.get(f"/tickets/{ticket_id}/classification")
    assert cls_resp.status_code == 200
    assert cls_resp.json()["classification"]["category"]

    dup_resp = client.get(f"/tickets/{ticket_id}/duplicates")
    assert dup_resp.status_code == 200
    dupes = dup_resp.json()["duplicates"]
    assert isinstance(dupes, list)
    if dupes:
        assert "details" in dupes[0]
        assert isinstance(dupes[0]["details"], dict)

    rsp_resp = client.get(f"/tickets/{ticket_id}/response")
    assert rsp_resp.status_code == 200
    assert rsp_resp.json()["response_draft"]["draft_text"]


def test_similar_account_access_tickets_are_flagged_as_duplicates() -> None:
    unique_user = f"qa{uuid4().hex[:8]}"
    first = client.post(
        "/tickets",
        json={
            "subject": "Lost access to my account",
            "description": f"I no longer can login to my profile (username {unique_user})",
            "customer_tier": "Standard",
            "environment": "Prod",
            "outage_signal": False,
            "region": "EMEA",
            "sla_tier": "Business",
        },
    )
    assert first.status_code == 200

    second = client.post(
        "/tickets",
        json={
            "subject": "Unable to access",
            "description": f"I am not able to access my account. Here is the username {unique_user}",
            "customer_tier": "Standard",
            "environment": "Prod",
            "outage_signal": False,
            "region": "EMEA",
            "sla_tier": "Business",
        },
    )
    assert second.status_code == 200
    dupes = second.json()["duplicates"]
    assert len(dupes) >= 1
    assert any(d["recommendation"] in {"link", "merge"} for d in dupes)
