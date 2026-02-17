from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class DuplicateTicket:
    ticket_id: str
    subject: str
    description: str
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class DuplicateCandidate:
    ticket_id: str
    base_score: float
    similarity_score: float
    recommendation: str
    rationale: str
    details: Dict[str, object] = field(default_factory=dict)


@dataclass
class DuplicateQueryResult:
    ticket_id: str
    candidates: list[DuplicateCandidate]


@dataclass
class DuplicateFeedback:
    ticket_id: str
    candidate_ticket_id: str
    decision: str
    actor: str = "agent"
    reason: Optional[str] = None
