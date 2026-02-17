from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List

from models.classification import ClassificationResult
from models.duplicate import DuplicateQueryResult
from models.extraction import ExtractionResult
from models.preprocessing import PreprocessResult
from models.response import ResponseDraftResult
from models.routing import RoutingDecision


@dataclass
class WorkflowRequest:
    ticket_id: str
    subject: str
    description: str
    customer_tier: str = "Standard"
    environment: str = "Prod"
    outage_signal: bool = False
    region: str = "NA"
    sla_tier: str = "Standard"


@dataclass
class WorkflowResult:
    ticket_id: str
    trace_id: str
    preprocessing: PreprocessResult
    classification: ClassificationResult
    extraction: ExtractionResult
    duplicates: DuplicateQueryResult
    response_draft: ResponseDraftResult
    routing: RoutingDecision
    processed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ShadowComparisonResult:
    ticket_id: str
    divergence_rate: float
    differences: Dict[str, Dict[str, object]] = field(default_factory=dict)
    recommended_action: str = "proceed"


@dataclass
class RolloutState:
    current_stage: str
    history: List[str] = field(default_factory=list)


@dataclass
class IncidentRecord:
    incident_id: str
    stage: str
    reason: str
    sev_level: str
    actions: List[str] = field(default_factory=list)


@dataclass
class ModelReviewRecord:
    model_version: str
    review_date: datetime
    metrics: Dict[str, float]
    retrain_required: bool
    action_items: List[str] = field(default_factory=list)
