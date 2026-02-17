from typing import Dict, List

from core.routing_rules import (
    VALID_PRIORITIES,
    base_team_for,
    escalation_for,
    priority_for,
)
from models.routing import (
    ReassignmentEvent,
    ReassignmentRequest,
    RoutingDecision,
    RoutingRequest,
)


class RoutingService:
    def __init__(self) -> None:
        self._decisions: Dict[str, RoutingDecision] = {}
        self._reassignment_log: List[ReassignmentEvent] = []

    def route(self, request: RoutingRequest) -> RoutingDecision:
        assigned_team = base_team_for(request.category, request.region)
        priority_queue = priority_for(request.severity, request.sla_tier)
        escalation_required, on_call_notified, escalation_rationale = escalation_for(
            request.severity,
            request.outage_signal,
            request.category,
        )

        rationale = [
            f"team selected by category={request.category} and region={request.region}",
            f"priority selected by severity={request.severity} and sla_tier={request.sla_tier}",
        ] + escalation_rationale

        notifications: List[str] = []
        if escalation_required:
            notifications.append(f"Escalation opened for {request.ticket_id}")
        if on_call_notified:
            notifications.append("On-call notified")

        decision = RoutingDecision(
            ticket_id=request.ticket_id,
            assigned_team=assigned_team,
            priority_queue=priority_queue,
            escalation_required=escalation_required,
            on_call_notified=on_call_notified,
            rationale=rationale,
            notifications=notifications,
        )

        self._decisions[request.ticket_id] = decision
        return decision

    def manual_reassign(self, request: ReassignmentRequest) -> RoutingDecision:
        if request.ticket_id not in self._decisions:
            raise KeyError(f"Ticket {request.ticket_id} has no existing routing decision")

        if request.new_priority_queue not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority queue: {request.new_priority_queue}")

        decision = self._decisions[request.ticket_id]
        event = ReassignmentEvent(
            ticket_id=request.ticket_id,
            old_team=decision.assigned_team,
            new_team=request.new_team,
            old_priority_queue=decision.priority_queue,
            new_priority_queue=request.new_priority_queue,
            actor=request.actor,
            reason=request.reason,
            metadata={"type": "manual_reassignment"},
        )

        decision.assigned_team = request.new_team
        decision.priority_queue = request.new_priority_queue
        decision.rationale.append(f"manually reassigned by {request.actor}: {request.reason}")

        self._reassignment_log.append(event)
        return decision

    def get_reassignment_log(self) -> List[ReassignmentEvent]:
        return self._reassignment_log.copy()
