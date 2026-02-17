from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class PreprocessInput:
    ticket_id: str
    subject: str
    description: str


@dataclass
class PreprocessResult:
    ticket_id: str
    language: str
    translation_applied: bool
    clean_subject: str
    clean_description: str
    normalized_text: str
    sections: Dict[str, str] = field(default_factory=dict)


@dataclass
class AuditEvent:
    actor: str
    role: str
    action: str
    resource: str
    allowed: bool
    reason: str
    metadata: Dict[str, Any] = field(default_factory=dict)
