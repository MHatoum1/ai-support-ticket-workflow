import hashlib
import re
from copy import deepcopy
from typing import Any, Dict, List

from models.preprocessing import AuditEvent


class AccessController:
    """Simple RBAC policy controller for ticket data access."""

    _POLICY: Dict[str, Dict[str, bool]] = {
        "support_agent": {
            "ticket:read": True,
            "ticket:write": True,
            "pii:read_raw": False,
            "audit:read": False,
        },
        "security_admin": {
            "ticket:read": True,
            "ticket:write": True,
            "pii:read_raw": True,
            "audit:read": True,
        },
        "analytics": {
            "ticket:read": True,
            "ticket:write": False,
            "pii:read_raw": False,
            "audit:read": True,
        },
    }

    def is_allowed(self, role: str, action: str) -> bool:
        role_policy = self._POLICY.get(role, {})
        return role_policy.get(action, False)

    def require_allowed(self, role: str, action: str) -> None:
        if not self.is_allowed(role, action):
            raise PermissionError(f"Role '{role}' is not allowed to perform '{action}'")


class SecureDataPipeline:
    EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
    PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}\b")
    ACCOUNT_ID_RE = re.compile(
        r"\b(?:acct[-_ ]?[A-Za-z0-9-]{4,}|account[-_ ]?id\s*[:#-]?\s*[A-Za-z0-9-]{4,})\b",
        re.IGNORECASE,
    )
    CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")

    def __init__(self) -> None:
        self._audit_log: List[AuditEvent] = []

    def mask_text(self, text: str) -> str:
        masked = self.EMAIL_RE.sub("[MASKED_EMAIL]", text)
        masked = self.PHONE_RE.sub("[MASKED_PHONE]", masked)
        masked = self.ACCOUNT_ID_RE.sub("[MASKED_ACCOUNT_ID]", masked)
        masked = self.CARD_RE.sub("[MASKED_PAYMENT]", masked)
        return masked

    def mask_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        clone = deepcopy(payload)
        return self._mask_recursive(clone)

    def tokenize_identifier(self, value: str) -> str:
        digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
        return f"tok_{digest}"

    def log_access(self, event: AuditEvent) -> None:
        self._audit_log.append(event)

    def get_audit_log(self) -> List[AuditEvent]:
        return self._audit_log.copy()

    def _mask_recursive(self, value: Any) -> Any:
        if isinstance(value, str):
            return self.mask_text(value)
        if isinstance(value, list):
            return [self._mask_recursive(item) for item in value]
        if isinstance(value, dict):
            return {k: self._mask_recursive(v) for k, v in value.items()}
        return value

