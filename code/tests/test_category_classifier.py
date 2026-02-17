import pytest

from core.category import classify_category


@pytest.mark.parametrize(
    "subject,description,expected",
    [
        ("Payment failed", "My invoice charge was incorrect", "Billing"),
        ("Login issue", "Access denied after MFA", "Account Access"),
        ("Need API help", "Our webhook returns 401", "Integration/API"),
    ],
)
def test_category_classifier_expected_labels(subject: str, description: str, expected: str) -> None:
    label, confidence = classify_category(subject, description)
    assert label == expected
    assert 0.0 < confidence <= 1.0


def test_category_classifier_fallback_to_general_inquiry() -> None:
    label, confidence = classify_category("Question", "Need guidance")
    assert label == "General Inquiry"
    assert confidence <= 0.7
