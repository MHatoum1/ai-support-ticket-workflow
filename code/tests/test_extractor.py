from core.extractor import FieldExtractor


def test_structured_field_extraction_for_required_entities() -> None:
    extractor = FieldExtractor()
    fields = extractor.extract(
        subject="API errors in production",
        description=(
            "Customer Name: Jane Doe\n"
            "Account ID: ACCT-99221\n"
            "Product: Payments API\n"
            "Environment: Production\n"
            "Error Message: Timeout when posting /v1/charges\n"
            "Timestamp: 2026-02-15T10:30:00Z\n"
            "Steps to Reproduce: Call endpoint with valid token\n"
            "Region: EMEA\n"
            "Attached screenshot.png and error.log"
        ),
    )

    assert fields["customer_name"].value == "Jane Doe"
    assert fields["account_id"].value == "ACCT-99221"
    assert fields["product_name"].value == "Payments API"
    assert fields["environment"].value == "Prod"
    assert "Timeout" in fields["error_message"].value
    assert fields["timestamp_of_issue"].value == "2026-02-15T10:30:00Z"
    assert "endpoint" in fields["steps_to_reproduce"].value
    assert fields["affected_region"].value == "EMEA"
    assert fields["attachments_referenced"].value is not None

