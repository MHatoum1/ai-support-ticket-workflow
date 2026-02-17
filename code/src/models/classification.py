from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class TicketInput:
    ticket_id: str
    subject: str
    description: str
    customer_tier: str = "Standard"
    environment: str = "Prod"
    outage_signal: bool = False


@dataclass
class ClassificationResult:
    category: str
    category_confidence: float
    severity: str
    severity_confidence: float
    severity_rationale: str
    rule_signals: List[str] = field(default_factory=list)


@dataclass
class OverrideRequest:
    ticket_id: str
    category: Optional[str] = None
    severity: Optional[str] = None
    reason: str = ""
    actor: str = "agent"


@dataclass
class OverrideEvent:
    ticket_id: str
    original: Dict[str, str]
    updated: Dict[str, str]
    reason: str
    actor: str
