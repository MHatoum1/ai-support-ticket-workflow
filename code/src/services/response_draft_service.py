from core.response_policy import STYLE_GUIDE, compliance_flags_for_text
from core.response_template import build_response_draft, clarification_snippets
from models.response import ResponseDraftRequest, ResponseDraftResult


class ResponseDraftService:
    def generate(self, request: ResponseDraftRequest) -> ResponseDraftResult:
        draft_text, disclaimers = build_response_draft(
            category=request.category,
            severity=request.severity,
            customer_name=request.customer_name,
            extracted_details=request.extracted_details,
            missing_fields=request.missing_fields,
            troubleshooting_steps=request.troubleshooting_steps,
        )

        flags = compliance_flags_for_text(draft_text)

        payload = {
            "ticket_id": request.ticket_id,
            "style_guide": STYLE_GUIDE,
            "editable": True,
            "review_required": True,
            "clarification_snippets": clarification_snippets(request.missing_fields),
            "draft_text": draft_text,
            "compliance_flags": flags,
        }

        return ResponseDraftResult(
            ticket_id=request.ticket_id,
            draft_text=draft_text,
            compliance_flags=flags,
            disclaimers=disclaimers,
            editable=True,
            review_required=True,
            agent_payload=payload,
        )
