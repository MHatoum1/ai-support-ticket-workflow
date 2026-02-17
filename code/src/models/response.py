from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ResponseDraftRequest:
    ticket_id: str
    category: str
    severity: str
    customer_name: str | None = None
    extracted_details: Dict[str, str] = field(default_factory=dict)
    missing_fields: List[str] = field(default_factory=list)
    troubleshooting_steps: List[str] = field(default_factory=list)


@dataclass
class ResponseDraftResult:
    ticket_id: str
    draft_text: str
    compliance_flags: List[str] = field(default_factory=list)
    disclaimers: List[str] = field(default_factory=list)
    editable: bool = True
    review_required: bool = True
    agent_payload: Dict[str, object] = field(default_factory=dict)
