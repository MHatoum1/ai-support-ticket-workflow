import uuid

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from models.classification import OverrideRequest, TicketInput
from models.duplicate import DuplicateTicket
from models.workflow import WorkflowRequest
from services.classification_service import ClassificationService
from services.workflow_service import WorkflowService
from storage import get_storage


class TicketPayload(BaseModel):
    ticket_id: str = Field(..., min_length=1)
    subject: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    customer_tier: str = "Standard"
    environment: str = "Prod"
    outage_signal: bool = False


class OverridePayload(BaseModel):
    ticket_id: str
    category: str | None = None
    severity: str | None = None
    reason: str = ""
    actor: str = "agent"


class HistoricalTicketPayload(BaseModel):
    ticket_id: str
    subject: str
    description: str


class WorkflowPayload(BaseModel):
    ticket_id: str | None = None
    subject: str
    description: str
    customer_tier: str = "Standard"
    environment: str = "Prod"
    outage_signal: bool = False
    region: str = "NA"
    sla_tier: str = "Standard"


classification_service = ClassificationService()
workflow_service = WorkflowService()
storage = get_storage()
app = FastAPI(title="AI Support Ticket Workflow API", version="1.1.0")


def _generate_ticket_id() -> str:
    return f"TKT-{uuid.uuid4().hex[:10].upper()}"


@app.get("/")
async def root(request: Request):
    return {"status": "ok"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/classify")
def classify(payload: TicketPayload) -> dict:
    result = classification_service.classify_ticket(
        TicketInput(
            ticket_id=payload.ticket_id,
            subject=payload.subject,
            description=payload.description,
            customer_tier=payload.customer_tier,
            environment=payload.environment,
            outage_signal=payload.outage_signal,
        )
    )
    return {
        "ticket_id": payload.ticket_id,
        "category": result.category,
        "category_confidence": result.category_confidence,
        "severity": result.severity,
        "severity_confidence": result.severity_confidence,
        "severity_rationale": result.severity_rationale,
        "rule_signals": result.rule_signals,
    }


@app.post("/override")
def override(payload: OverridePayload) -> dict:
    try:
        updated = classification_service.apply_override(
            OverrideRequest(
                ticket_id=payload.ticket_id,
                category=payload.category,
                severity=payload.severity,
                reason=payload.reason,
                actor=payload.actor,
            )
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "ticket_id": payload.ticket_id,
        "category": updated.category,
        "category_confidence": updated.category_confidence,
        "severity": updated.severity,
        "severity_confidence": updated.severity_confidence,
    }


@app.get("/overrides")
def list_overrides() -> dict:
    events = classification_service.get_override_log()
    return {
        "count": len(events),
        "events": [
            {
                "ticket_id": event.ticket_id,
                "original": event.original,
                "updated": event.updated,
                "reason": event.reason,
                "actor": event.actor,
            }
            for event in events
        ],
    }


@app.post("/workflow/index-historical")
def index_historical(payload: list[HistoricalTicketPayload]) -> dict:
    tickets = [
        DuplicateTicket(
            ticket_id=item.ticket_id,
            subject=item.subject,
            description=item.description,
        )
        for item in payload
    ]
    workflow_service.index_historical_tickets(tickets)
    return {"indexed": len(tickets)}


@app.post("/workflow/process")
def process_workflow(payload: WorkflowPayload) -> dict:
    ticket_id = payload.ticket_id or _generate_ticket_id()
    result = workflow_service.process_ticket(
        WorkflowRequest(
            ticket_id=ticket_id,
            subject=payload.subject,
            description=payload.description,
            customer_tier=payload.customer_tier,
            environment=payload.environment,
            outage_signal=payload.outage_signal,
            region=payload.region,
            sla_tier=payload.sla_tier,
        )
    )

    return {
        "ticket_id": result.ticket_id,
        "trace_id": result.trace_id,
        "classification": {
            "category": result.classification.category,
            "category_confidence": result.classification.category_confidence,
            "severity": result.classification.severity,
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
                "ticket_id": candidate.ticket_id,
                "base_score": candidate.base_score,
                "similarity_score": candidate.similarity_score,
                "recommendation": candidate.recommendation,
                "rationale": candidate.rationale,
                "details": candidate.details,
            }
            for candidate in result.duplicates.candidates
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
    }


@app.get("/tickets")
def list_tickets() -> dict:
    runs = storage.list_workflow_runs()
    summaries = [
        {
            "ticket_id": item.get("ticket_id"),
            "trace_id": item.get("trace_id"),
            "processed_at": item.get("processed_at"),
            "category": item.get("classification", {}).get("category"),
            "severity": item.get("classification", {}).get("severity"),
            "assigned_team": item.get("routing", {}).get("assigned_team"),
            "priority_queue": item.get("routing", {}).get("priority_queue"),
        }
        for item in runs
    ]
    return {
        "count": len(summaries),
        "tickets": summaries,
        "ticket_details": runs,
    }


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str) -> dict:
    run = storage.get_workflow_run(ticket_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return run


@app.get("/tickets/{ticket_id}/classification")
def get_ticket_classification(ticket_id: str) -> dict:
    run = storage.get_workflow_run(ticket_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return {"ticket_id": ticket_id, "classification": run.get("classification", {})}


@app.get("/tickets/{ticket_id}/duplicates")
def get_ticket_duplicates(ticket_id: str) -> dict:
    run = storage.get_workflow_run(ticket_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    duplicates = run.get("duplicates", [])
    historical_index = {item.get("ticket_id"): item for item in storage.list_historical_tickets()}

    enriched = []
    for candidate in duplicates:
        if isinstance(candidate, dict) and candidate.get("details"):
            enriched.append(candidate)
            continue

        candidate_id = candidate.get("ticket_id") if isinstance(candidate, dict) else None
        historical = historical_index.get(candidate_id, {})
        details = {
            "subject": historical.get("subject", ""),
            "description": historical.get("description", ""),
            "metadata": historical.get("metadata", {}),
        }

        if isinstance(candidate, dict):
            enriched.append({**candidate, "details": details})
        else:
            enriched.append({"details": details})

    return {"ticket_id": ticket_id, "duplicates": enriched}


@app.get("/tickets/{ticket_id}/response")
def get_ticket_response(ticket_id: str) -> dict:
    run = storage.get_workflow_run(ticket_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return {"ticket_id": ticket_id, "response_draft": run.get("response_draft", {})}


@app.post("/tickets")
def create_ticket(payload: WorkflowPayload) -> dict:
    return process_workflow(payload)
