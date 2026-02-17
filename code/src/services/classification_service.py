from typing import Dict, List

from core.category import classify_category
from core.severity import classify_severity
from core.taxonomy import ALLOWED_CATEGORIES, ALLOWED_SEVERITIES
from models.classification import ClassificationResult, OverrideEvent, OverrideRequest, TicketInput
from storage import StorageInterface, get_storage


class ClassificationService:
    def __init__(self, storage: StorageInterface | None = None) -> None:
        self._storage = storage or get_storage()
        self._results: Dict[str, ClassificationResult] = {}
        self._override_log: List[OverrideEvent] = []

        for ticket_id, payload in self._storage.list_classifications().items():
            self._results[ticket_id] = self._deserialize_result(payload)

        for payload in self._storage.list_override_events():
            self._override_log.append(
                OverrideEvent(
                    ticket_id=payload["ticket_id"],
                    original=payload["original"],
                    updated=payload["updated"],
                    reason=payload.get("reason", ""),
                    actor=payload.get("actor", "agent"),
                )
            )

    def classify_ticket(self, ticket: TicketInput) -> ClassificationResult:
        category, category_confidence = classify_category(ticket.subject, ticket.description)
        severity, severity_confidence, rationale, signals = classify_severity(
            ticket.subject,
            ticket.description,
            ticket.customer_tier,
            ticket.environment,
            ticket.outage_signal,
        )

        result = ClassificationResult(
            category=category,
            category_confidence=category_confidence,
            severity=severity,
            severity_confidence=severity_confidence,
            severity_rationale=rationale,
            rule_signals=signals,
        )
        self._results[ticket.ticket_id] = result
        self._storage.save_classification(ticket.ticket_id, self._serialize_result(result))
        return result

    def apply_override(self, request: OverrideRequest) -> ClassificationResult:
        if request.ticket_id not in self._results:
            stored = self._storage.get_classification(request.ticket_id)
            if stored is not None:
                self._results[request.ticket_id] = self._deserialize_result(stored)

        if request.ticket_id not in self._results:
            raise KeyError(f"Ticket {request.ticket_id} has no prior classification")

        current = self._results[request.ticket_id]
        original = {"category": current.category, "severity": current.severity}

        if request.category:
            if request.category not in ALLOWED_CATEGORIES:
                raise ValueError(f"Unsupported category: {request.category}")
            current.category = request.category
            current.category_confidence = 1.0

        if request.severity:
            if request.severity not in ALLOWED_SEVERITIES:
                raise ValueError(f"Unsupported severity: {request.severity}")
            current.severity = request.severity
            current.severity_confidence = 1.0

        updated = {"category": current.category, "severity": current.severity}
        event = OverrideEvent(
            ticket_id=request.ticket_id,
            original=original,
            updated=updated,
            reason=request.reason,
            actor=request.actor,
        )
        self._override_log.append(event)

        self._storage.save_classification(request.ticket_id, self._serialize_result(current))
        self._storage.save_override_event(
            {
                "ticket_id": request.ticket_id,
                "original": original,
                "updated": updated,
                "reason": request.reason,
                "actor": request.actor,
            }
        )

        return current

    def get_override_log(self) -> List[OverrideEvent]:
        return self._override_log.copy()

    def _serialize_result(self, result: ClassificationResult) -> Dict[str, object]:
        return {
            "category": result.category,
            "category_confidence": result.category_confidence,
            "severity": result.severity,
            "severity_confidence": result.severity_confidence,
            "severity_rationale": result.severity_rationale,
            "rule_signals": list(result.rule_signals),
        }

    def _deserialize_result(self, payload: Dict[str, object]) -> ClassificationResult:
        return ClassificationResult(
            category=str(payload["category"]),
            category_confidence=float(payload["category_confidence"]),
            severity=str(payload["severity"]),
            severity_confidence=float(payload["severity_confidence"]),
            severity_rationale=str(payload.get("severity_rationale", "")),
            rule_signals=list(payload.get("rule_signals", [])),
        )
