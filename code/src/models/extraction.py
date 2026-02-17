from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ExtractionRequest:
    ticket_id: str
    subject: str
    description: str
    category: str = "General Inquiry"


@dataclass
class FieldValue:
    value: Optional[str]
    confidence: float
    valid: bool
    source: str


@dataclass
class ExtractionResult:
    ticket_id: str
    extracted_fields: Dict[str, FieldValue] = field(default_factory=dict)
    missing_fields: List[str] = field(default_factory=list)
    clarification_questions: List[str] = field(default_factory=list)
    validation_errors: List[str] = field(default_factory=list)
    extraction_confidence: float = 0.0
    agent_payload: Dict[str, object] = field(default_factory=dict)
