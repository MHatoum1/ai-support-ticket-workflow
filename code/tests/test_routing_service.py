import pytest

from models.routing import ReassignmentRequest, RoutingRequest
from services.routing_service import RoutingService


def test_routing_engine_category_severity_sla_geography() -> None:
    service = RoutingService()
    decision = service.route(
        RoutingRequest(
            ticket_id="RT-1",
            category="Integration/API",
            severity="Medium",
            region="EMEA",
            sla_tier="Standard",
            outage_signal=False,
        )
    )

    assert decision.assigned_team == "Integrations Team (EMEA)"
    assert decision.priority_queue == "P3"
    assert decision.escalation_required is False


def test_escalation_and_oncall_for_critical_or_outage() -> None:
    service = RoutingService()

    critical = service.route(
        RoutingRequest(
            ticket_id="RT-2",
            category="Technical Issue",
            severity="Critical",
            region="NA",
            sla_tier="Standard",
            outage_signal=False,
        )
    )
    assert critical.escalation_required is True
    assert critical.on_call_notified is True
    assert critical.priority_queue == "P1"

    outage = service.route(
        RoutingRequest(
            ticket_id="RT-3",
            category="Technical Issue",
            severity="High",
            region="APAC",
            sla_tier="Standard",
            outage_signal=True,
        )
    )
    assert outage.escalation_required is True
    assert outage.on_call_notified is True
    assert any("On-call notified" in n for n in outage.notifications)


def test_priority_queue_mapping_and_sla_boost() -> None:
    service = RoutingService()

    low_standard = service.route(
        RoutingRequest(
            ticket_id="RT-4",
            category="Billing",
            severity="Low",
            region="NA",
            sla_tier="Standard",
        )
    )
    assert low_standard.priority_queue == "P4"

    medium_enterprise = service.route(
        RoutingRequest(
            ticket_id="RT-5",
            category="Billing",
            severity="Medium",
            region="NA",
            sla_tier="Enterprise",
        )
    )
    assert medium_enterprise.priority_queue == "P2"


def test_manual_reassignment_controls_and_audit_log() -> None:
    service = RoutingService()
    service.route(
        RoutingRequest(
            ticket_id="RT-6",
            category="General Inquiry",
            severity="Low",
            region="NA",
            sla_tier="Standard",
        )
    )

    updated = service.manual_reassign(
        ReassignmentRequest(
            ticket_id="RT-6",
            new_team="Platform Engineering Support (NA)",
            new_priority_queue="P3",
            actor="agent_42",
            reason="Issue has technical impact",
        )
    )

    assert updated.assigned_team == "Platform Engineering Support (NA)"
    assert updated.priority_queue == "P3"
    assert any("manually reassigned" in line for line in updated.rationale)

    log = service.get_reassignment_log()
    assert len(log) == 1
    assert log[0].actor == "agent_42"
    assert log[0].old_priority_queue == "P4"
    assert log[0].new_priority_queue == "P3"


def test_manual_reassignment_validation() -> None:
    service = RoutingService()

    with pytest.raises(KeyError):
        service.manual_reassign(
            ReassignmentRequest(
                ticket_id="missing",
                new_team="Any Team",
                new_priority_queue="P2",
                actor="agent",
                reason="test",
            )
        )

    service.route(
        RoutingRequest(
            ticket_id="RT-7",
            category="Billing",
            severity="Medium",
            region="NA",
            sla_tier="Standard",
        )
    )

    with pytest.raises(ValueError):
        service.manual_reassign(
            ReassignmentRequest(
                ticket_id="RT-7",
                new_team="Billing Support (NA)",
                new_priority_queue="PX",
                actor="agent",
                reason="invalid priority",
            )
        )
