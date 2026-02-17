from models.duplicate import DuplicateTicket
from models.workflow import WorkflowRequest
from services.workflow_service import WorkflowService


def test_end_to_end_workflow_runs_full_pipeline() -> None:
    svc = WorkflowService()
    svc.index_historical_tickets(
        [
            DuplicateTicket(
                ticket_id="H-E2E-1",
                subject="Payment API timeout",
                description="Prod timeout on /v1/charges for multiple users",
            )
        ]
    )

    result = svc.process_ticket(
        WorkflowRequest(
            ticket_id="E2E-100",
            subject="Payment API timeout in production",
            description=(
                "Customer Name: Alex Doe\n"
                "Account ID: ACCT-10001\n"
                "Product: Payments API\n"
                "Environment: Production\n"
                "Error Message: timeout on /v1/charges\n"
                "Steps to Reproduce: call endpoint and wait\n"
                "Timestamp: 2026-02-16T11:00:00Z\n"
                "Region: NA"
            ),
            customer_tier="Enterprise",
            environment="Prod",
            outage_signal=False,
            region="NA",
            sla_tier="Enterprise",
        )
    )

    assert result.trace_id
    assert result.classification.category in {
        "Technical Issue",
        "Integration/API",
        "Billing",
    }
    assert result.extraction.extraction_confidence > 0.0
    assert result.response_draft.editable is True
    assert result.routing.priority_queue in {"P1", "P2", "P3", "P4"}
    assert len(result.duplicates.candidates) >= 1


def test_end_to_end_observability_traceability() -> None:
    svc = WorkflowService()
    svc.process_ticket(
        WorkflowRequest(
            ticket_id="E2E-101",
            subject="Login issue",
            description="Account ID: ACCT-2200\nEnvironment: Prod\nError Message: access denied",
            environment="Prod",
        )
    )

    records = svc.observability_service().get_decision_log()
    assert len(records) >= 3
    assert all(record.ticket_id == "E2E-101" for record in records)
    assert {r.decision_type for r in records} >= {"classification", "extraction", "routing"}
