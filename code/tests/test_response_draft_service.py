from models.response import ResponseDraftRequest
from services.response_draft_service import ResponseDraftService


def test_response_template_uses_context_and_tone() -> None:
    service = ResponseDraftService()
    result = service.generate(
        ResponseDraftRequest(
            ticket_id="R-1",
            category="Technical Issue",
            severity="High",
            customer_name="Sam",
            extracted_details={
                "product_name": "Payments API",
                "environment": "Prod",
                "error_message": "timeout on /v1/charges",
            },
            troubleshooting_steps=[
                "Retry with a new token",
                "Check service status page",
            ],
        )
    )

    assert "Hi Sam" in result.draft_text
    assert "product: Payments API" in result.draft_text
    assert "environment: Prod" in result.draft_text
    assert "Suggested checks you can try:" in result.draft_text


def test_required_disclaimers_and_no_commitment_safeguard() -> None:
    service = ResponseDraftService()
    result = service.generate(
        ResponseDraftRequest(
            ticket_id="R-2",
            category="Security/Compliance",
            severity="Critical",
            extracted_details={"environment": "Prod"},
        )
    )

    assert len(result.disclaimers) >= 2
    assert any("high priority" in d.lower() for d in result.disclaimers)
    assert any("security reasons" in d.lower() for d in result.disclaimers)
    assert "verified findings" in result.draft_text.lower()


def test_missing_info_snippets_when_fields_absent() -> None:
    service = ResponseDraftService()
    result = service.generate(
        ResponseDraftRequest(
            ticket_id="R-3",
            category="Billing",
            severity="Medium",
            missing_fields=["account_id", "timestamp_of_issue"],
        )
    )

    assert "please share" in result.draft_text.lower()
    snippets = result.agent_payload["clarification_snippets"]
    assert "Please provide the account id." in snippets
    assert "Please provide the timestamp of issue." in snippets


def test_editable_agent_review_payload() -> None:
    service = ResponseDraftService()
    result = service.generate(
        ResponseDraftRequest(
            ticket_id="R-4",
            category="Technical Issue",
            severity="Low",
        )
    )

    assert result.editable is True
    assert result.review_required is True
    assert result.agent_payload["editable"] is True
    assert result.agent_payload["review_required"] is True


def test_prohibited_language_detection_flags_non_compliant_text() -> None:
    service = ResponseDraftService()
    result = service.generate(
        ResponseDraftRequest(
            ticket_id="R-5",
            category="Technical Issue",
            severity="Low",
            extracted_details={"error_message": "we guarantee this is fixed"},
        )
    )

    # generator should not insert prohibited phrases by default
    assert len(result.compliance_flags) >= 1

    # direct policy check validates detector behavior
    from core.response_policy import compliance_flags_for_text

    flags = compliance_flags_for_text("We guarantee this will be 100% fixed")
    assert len(flags) >= 1

