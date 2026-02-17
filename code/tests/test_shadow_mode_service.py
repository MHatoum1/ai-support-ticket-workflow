from models.workflow import WorkflowRequest
from services.shadow_mode_service import ShadowModeService
from services.workflow_service import WorkflowService


def test_shadow_mode_comparison_detects_differences() -> None:
    primary_workflow = WorkflowService()
    candidate_workflow = WorkflowService()

    primary = primary_workflow.process_ticket(
        WorkflowRequest(
            ticket_id="SH-1",
            subject="Cannot login",
            description="Account ID: ACCT-1\nEnvironment: Prod\nError Message: access denied",
            region="NA",
            sla_tier="Standard",
        )
    )

    candidate = candidate_workflow.process_ticket(
        WorkflowRequest(
            ticket_id="SH-1",
            subject="Cannot login",
            description="Account ID: ACCT-1\nEnvironment: Prod\nError Message: access denied",
            region="EMEA",
            sla_tier="Enterprise",
        )
    )

    shadow = ShadowModeService(divergence_threshold=0.1)
    result = shadow.compare(primary, candidate)

    assert result.ticket_id == "SH-1"
    assert result.divergence_rate > 0.0
    assert result.recommended_action in {"hold", "proceed"}
    assert len(result.differences) >= 1


def test_shadow_mode_logs_runs() -> None:
    primary_workflow = WorkflowService()
    candidate_workflow = WorkflowService()

    primary = primary_workflow.process_ticket(
        WorkflowRequest(
            ticket_id="SH-2",
            subject="Billing question",
            description="Account ID: ACCT-2\nProduct: Billing\nTimestamp: 2026-02-16T08:00:00Z",
        )
    )
    candidate = candidate_workflow.process_ticket(
        WorkflowRequest(
            ticket_id="SH-2",
            subject="Billing question",
            description="Account ID: ACCT-2\nProduct: Billing\nTimestamp: 2026-02-16T08:00:00Z",
        )
    )

    shadow = ShadowModeService()
    shadow.compare(primary, candidate)
    assert len(shadow.get_runs()) == 1
