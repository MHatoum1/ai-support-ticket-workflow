from models.extraction import ExtractionRequest
from services.field_extraction_service import FieldExtractionService


def test_missing_fields_detection_per_ticket_type() -> None:
    service = FieldExtractionService()
    result = service.process(
        ExtractionRequest(
            ticket_id="T-300",
            category="Technical Issue",
            subject="Prod issue",
            description="Account ID: ACCT-1000\nEnvironment: Prod\nError Message: 500 internal error",
        )
    )

    assert "product_name" in result.missing_fields
    assert "timestamp_of_issue" in result.missing_fields
    assert "steps_to_reproduce" in result.missing_fields


def test_clarification_questions_generated_for_missing_fields() -> None:
    service = FieldExtractionService()
    result = service.process(
        ExtractionRequest(
            ticket_id="T-301",
            category="Billing",
            subject="Billing help",
            description="Product: Invoicing",
        )
    )

    assert len(result.clarification_questions) >= 1
    assert any("account ID" in question for question in result.clarification_questions)


def test_confidence_and_validation_checks() -> None:
    service = FieldExtractionService()
    result = service.process(
        ExtractionRequest(
            ticket_id="T-302",
            category="Technical Issue",
            subject="Issue",
            description=(
                "Account ID: BAD!\n"
                "Product: Billing UI\n"
                "Environment: Sandbox\n"
                "Timestamp: 2026-99-99T25:61:00Z\n"
                "Error Message: invalid state"
            ),
        )
    )

    assert result.extraction_confidence > 0.0
    assert len(result.validation_errors) >= 2


def test_agent_payload_contains_missing_field_summary() -> None:
    service = FieldExtractionService()
    result = service.process(
        ExtractionRequest(
            ticket_id="T-303",
            category="Account Access",
            subject="Cannot login",
            description="Account ID: ACCT-1010\nEnvironment: Prod",
        )
    )

    payload = result.agent_payload
    assert payload["ticket_id"] == "T-303"
    assert "missing_fields_summary" in payload
    assert payload["extracted_fields"]["account_id"]["value"] == "ACCT-1010"

