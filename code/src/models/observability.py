from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class DecisionAuditRecord:
    ticket_id: str
    decision_type: str
    model_version: str
    confidence: float
    rationale: str
    latency_ms: int
    error: bool = False
    timestamp: datetime = field(default_factory=utc_now)


@dataclass
class CorrectionEvent:
    ticket_id: str
    field_name: str
    old_value: str
    new_value: str
    actor: str
    reason: str
    timestamp: datetime = field(default_factory=utc_now)


@dataclass
class AlertEvent:
    alert_type: str
    severity: str
    message: str
    metric_value: float
    threshold: float
    timestamp: datetime = field(default_factory=utc_now)


@dataclass
class DashboardSnapshot:
    kpis: Dict[str, float]
    model_quality_trends: List[Dict[str, object]]
    throughput_trends: List[Dict[str, object]]
    model_version_breakdown: Dict[str, int]


@dataclass
class RetentionResult:
    removed_decisions: int
    removed_corrections: int


@dataclass
class DeletionResult:
    removed_decisions: int
    removed_corrections: int
    ticket_id: Optional[str] = None
