import pytest

from models.preprocessing import AuditEvent
from core.security import AccessController, SecureDataPipeline


def test_access_controller_enforces_policy() -> None:
    ac = AccessController()
    assert ac.is_allowed("support_agent", "ticket:read") is True
    assert ac.is_allowed("support_agent", "pii:read_raw") is False

    with pytest.raises(PermissionError):
        ac.require_allowed("support_agent", "pii:read_raw")


def test_secure_pipeline_masks_pii_in_text_and_payload() -> None:
    pipeline = SecureDataPipeline()
    payload = {
        "description": "Contact me at user@example.com or +1 415-555-1212. account id: ACCT-778899.",
        "notes": ["card 4242 4242 4242 4242"],
    }

    masked = pipeline.mask_payload(payload)
    text = masked["description"]

    assert "user@example.com" not in text
    assert "415-555-1212" not in text
    assert "ACCT-778899" not in text
    assert "[MASKED_EMAIL]" in text
    assert "[MASKED_PHONE]" in text
    assert "[MASKED_ACCOUNT_ID]" in text
    assert "[MASKED_PAYMENT]" in masked["notes"][0]


def test_secure_pipeline_tokenization_and_audit_log() -> None:
    pipeline = SecureDataPipeline()
    token = pipeline.tokenize_identifier("ACCT-00112233")

    assert token.startswith("tok_")
    assert len(token) == 20

    event = AuditEvent(
        actor="agent_1",
        role="support_agent",
        action="ticket:read",
        resource="ticket:T-10",
        allowed=True,
        reason="case investigation",
        metadata={"trace_id": "abc-123"},
    )
    pipeline.log_access(event)

    log = pipeline.get_audit_log()
    assert len(log) == 1
    assert log[0].metadata["trace_id"] == "abc-123"

