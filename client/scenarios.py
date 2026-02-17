"""Predefined client scenarios for the ticket workflow API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict

from qa_client import QAClient


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    runner: Callable[[str], dict]


def scenario_health(base_url: str) -> dict:
    client = QAClient(base_url)
    return {"endpoint": "/health", "response": client.health()}


def scenario_classify_critical(base_url: str) -> dict:
    client = QAClient(base_url)

    payload = {
        "subject": "Production outage",
        "description": "Service is down and all users are blocked.",
        "customer_tier": "Enterprise",
        "environment": "Prod",
        "outage_signal": True,
        "region": "NA",
        "sla_tier": "Enterprise",
    }
    response = client.create_ticket(payload)
    return {"endpoint": "/tickets", "request": payload, "response": response}


def scenario_classify_billing(base_url: str) -> dict:
    client = QAClient(base_url)

    payload = {
        "subject": "Invoice charged twice",
        "description": "Customer reports duplicate billing for invoice 8891.",
        "customer_tier": "Standard",
        "environment": "Prod",
        "outage_signal": False,
        "region": "NA",
        "sla_tier": "Standard",
    }
    response = client.create_ticket(payload)
    return {"endpoint": "/tickets", "request": payload, "response": response}


def scenario_override_flow(base_url: str) -> dict:
    import httpx

    classify_payload = {
        "ticket_id": "CLI-1003",
        "subject": "Access denied after MFA",
        "description": "User cannot login and sees access denied.",
        "customer_tier": "Business",
        "environment": "Prod",
        "outage_signal": False,
    }
    override_payload = {
        "ticket_id": "CLI-1003",
        "category": "Account Access",
        "severity": "High",
        "reason": "Manual correction by client scenario",
        "actor": "client_user",
    }

    with httpx.Client(timeout=20.0) as client:
        classify_resp = client.post(f"{base_url}/classify", json=classify_payload)
        classify_resp.raise_for_status()

        override_resp = client.post(f"{base_url}/override", json=override_payload)
        override_resp.raise_for_status()

        overrides_resp = client.get(f"{base_url}/overrides")
        overrides_resp.raise_for_status()

    return {
        "steps": {
            "classify": {"request": classify_payload, "response": classify_resp.json()},
            "override": {"request": override_payload, "response": override_resp.json()},
            "overrides": {"response": overrides_resp.json()},
        }
    }


def scenario_workflow_end_to_end(base_url: str) -> dict:
    client = QAClient(base_url)

    historical = [
        {
            "ticket_id": "CLI-H-1",
            "subject": "Payment API timeout",
            "description": "Prod timeout on /v1/charges for some users",
        }
    ]

    ticket = {
        "subject": "Payment API timeout in production",
        "description": (
            "Customer Name: Taylor\n"
            "Account ID: ACCT-77701\n"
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
    }

    idx = client.index_historical(historical)
    process = client.create_ticket(ticket)

    return {
        "steps": {
            "index_historical": {"request": historical, "response": idx},
            "process_ticket": {"request": ticket, "response": process},
        }
    }


def get_scenarios() -> Dict[str, Scenario]:
    return {
        "health": Scenario(
            name="health",
            description="Check API health endpoint.",
            runner=scenario_health,
        ),
        "classify-critical": Scenario(
            name="classify-critical",
            description="Create and classify a production outage ticket.",
            runner=scenario_classify_critical,
        ),
        "classify-billing": Scenario(
            name="classify-billing",
            description="Create and classify a billing-related ticket.",
            runner=scenario_classify_billing,
        ),
        "override-flow": Scenario(
            name="override-flow",
            description="Classify a ticket, override it, then read override log.",
            runner=scenario_override_flow,
        ),
        "workflow-e2e": Scenario(
            name="workflow-e2e",
            description=(
                "Index historical tickets, then process a new ticket through full workflow "
                "(classification, extraction, duplicate comparison, draft, routing)."
            ),
            runner=scenario_workflow_end_to_end,
        ),
    }
