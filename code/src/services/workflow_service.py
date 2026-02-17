import uuid
from datetime import datetime, timezone
from typing import Iterable

from models.classification import TicketInput
from models.duplicate import DuplicateTicket
from models.extraction import ExtractionRequest
from models.preprocessing import PreprocessInput
from models.response import ResponseDraftRequest
from models.routing import RoutingRequest
from models.workflow import WorkflowRequest, WorkflowResult
from services.classification_service import ClassificationService
from services.duplicate_detection_service import DuplicateDetectionService
from services.field_extraction_service import FieldExtractionService
from services.observability_service import ObservabilityService
from services.response_draft_service import ResponseDraftService
from services.routing_service import RoutingService
from core.preprocessing import PreprocessingPipeline
from storage import StorageInterface, get_storage


class WorkflowService:
    def __init__(self, storage: StorageInterface | None = None) -> None:
        self._storage = storage or get_storage()
        self._preprocessing = PreprocessingPipeline()
        self._classification = ClassificationService(storage=self._storage)
        self._extraction = FieldExtractionService()
        self._duplicate = DuplicateDetectionService(storage=self._storage)
        self._response = ResponseDraftService()
        self._routing = RoutingService()
        self._observability = ObservabilityService()

    def index_historical_tickets(self, tickets: Iterable[DuplicateTicket]) -> None:
        self._duplicate.index_tickets(list(tickets))

    def process_ticket(self, request: WorkflowRequest) -> WorkflowResult:
        trace_id = str(uuid.uuid4())

        prep = self._preprocessing.process(
            PreprocessInput(
                ticket_id=request.ticket_id,
                subject=request.subject,
                description=request.description,
            )
        )

        classification = self._classification.classify_ticket(
            TicketInput(
                ticket_id=request.ticket_id,
                subject=prep.clean_subject,
                description=prep.clean_description,
                customer_tier=request.customer_tier,
                environment=request.environment,
                outage_signal=request.outage_signal,
            )
        )

        extraction = self._extraction.process(
            ExtractionRequest(
                ticket_id=request.ticket_id,
                subject=prep.clean_subject,
                description=prep.clean_description,
                category=classification.category,
            )
        )

        duplicate_query = self._duplicate.find_duplicates(
            DuplicateTicket(
                ticket_id=request.ticket_id,
                subject=prep.clean_subject,
                description=prep.clean_description,
                metadata={
                    "environment": request.environment,
                    "region": request.region,
                },
            ),
            top_k=3,
        )

        details = {
            key: field.value
            for key, field in extraction.extracted_fields.items()
            if field.value is not None
        }
        response = self._response.generate(
            ResponseDraftRequest(
                ticket_id=request.ticket_id,
                category=classification.category,
                severity=classification.severity,
                customer_name=details.get("customer_name"),
                extracted_details=details,
                missing_fields=extraction.missing_fields,
                troubleshooting_steps=[],
            )
        )

        routing = self._routing.route(
            RoutingRequest(
                ticket_id=request.ticket_id,
                category=classification.category,
                severity=classification.severity,
                region=request.region,
                sla_tier=request.sla_tier,
                outage_signal=request.outage_signal,
            )
        )

        now = datetime.now(timezone.utc)
        self._observability.record_decision(
            ticket_id=request.ticket_id,
            decision_type="classification",
            model_version="classification-v1",
            confidence=classification.category_confidence,
            rationale=classification.severity_rationale,
            latency_ms=220,
            timestamp=now,
        )
        self._observability.record_decision(
            ticket_id=request.ticket_id,
            decision_type="extraction",
            model_version="extraction-v1",
            confidence=extraction.extraction_confidence,
            rationale="field extraction and completeness",
            latency_ms=180,
            timestamp=now,
        )
        self._observability.record_decision(
            ticket_id=request.ticket_id,
            decision_type="routing",
            model_version="routing-v1",
            confidence=1.0,
            rationale="rules-based mapping",
            latency_ms=90,
            timestamp=now,
        )

        result = WorkflowResult(
            ticket_id=request.ticket_id,
            trace_id=trace_id,
            preprocessing=prep,
            classification=classification,
            extraction=extraction,
            duplicates=duplicate_query,
            response_draft=response,
            routing=routing,
            processed_at=now,
        )

        self._storage.save_workflow_run(
            request.ticket_id,
            {
                "ticket_id": result.ticket_id,
                "trace_id": result.trace_id,
                "input": {
                    "subject": request.subject,
                    "description": request.description,
                    "customer_tier": request.customer_tier,
                    "environment": request.environment,
                    "outage_signal": request.outage_signal,
                    "region": request.region,
                    "sla_tier": request.sla_tier,
                },
                "processed_at": result.processed_at.isoformat(),
                "classification": {
                    "category": result.classification.category,
                    "severity": result.classification.severity,
                    "category_confidence": result.classification.category_confidence,
                    "severity_confidence": result.classification.severity_confidence,
                    "severity_rationale": result.classification.severity_rationale,
                },
                "extraction": {
                    "missing_fields": result.extraction.missing_fields,
                    "extraction_confidence": result.extraction.extraction_confidence,
                    "validation_errors": result.extraction.validation_errors,
                    "extracted_fields": {
                        key: {
                            "value": field.value,
                            "confidence": field.confidence,
                            "valid": field.valid,
                            "source": field.source,
                        }
                        for key, field in result.extraction.extracted_fields.items()
                    },
                },
                "duplicates": [
                    {
                        "ticket_id": c.ticket_id,
                        "base_score": c.base_score,
                        "similarity_score": c.similarity_score,
                        "recommendation": c.recommendation,
                        "rationale": c.rationale,
                        "details": c.details,
                    }
                    for c in result.duplicates.candidates
                ],
                "response_draft": {
                    "draft_text": result.response_draft.draft_text,
                    "disclaimers": result.response_draft.disclaimers,
                    "compliance_flags": result.response_draft.compliance_flags,
                    "editable": result.response_draft.editable,
                    "review_required": result.response_draft.review_required,
                },
                "routing": {
                    "assigned_team": result.routing.assigned_team,
                    "priority_queue": result.routing.priority_queue,
                    "escalation_required": result.routing.escalation_required,
                    "on_call_notified": result.routing.on_call_notified,
                    "rationale": result.routing.rationale,
                    "notifications": result.routing.notifications,
                },
            },
        )

        # Index processed ticket so subsequent submissions can be compared against it.
        self._duplicate.index_ticket(
            DuplicateTicket(
                ticket_id=request.ticket_id,
                subject=prep.clean_subject,
                description=prep.clean_description,
                metadata={
                    "environment": request.environment,
                    "region": request.region,
                    "category": classification.category,
                    "account_id": details.get("account_id", ""),
                },
            )
        )

        return result

    def observability_service(self) -> ObservabilityService:
        return self._observability
