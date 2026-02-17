from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class RoutingRequest:
    ticket_id: str
    category: str
    severity: str
    region: str = "NA"
    sla_tier: str = "Standard"
    outage_signal: bool = False


@dataclass
class RoutingDecision:
    ticket_id: str
    assigned_team: str
    priority_queue: str
    escalation_required: bool
    on_call_notified: bool
    rationale: List[str] = field(default_factory=list)
    notifications: List[str] = field(default_factory=list)


@dataclass
class ReassignmentRequest:
    ticket_id: str
    new_team: str
    new_priority_queue: str
    actor: str
    reason: str


@dataclass
class ReassignmentEvent:
    ticket_id: str
    old_team: str
    new_team: str
    old_priority_queue: str
    new_priority_queue: str
    actor: str
    reason: str
    metadata: Dict[str, str] = field(default_factory=dict)
