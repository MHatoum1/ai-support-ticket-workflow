import re
from datetime import datetime
from typing import Dict, List

from models.extraction import FieldValue
from .requirements import ALLOWED_ENVIRONMENTS, ALLOWED_REGIONS


class FieldExtractor:
    def extract(self, subject: str, description: str) -> Dict[str, FieldValue]:
        text = f"{subject}\n{description}"
        lowered = text.lower()

        fields: Dict[str, FieldValue] = {
            "customer_name": self._extract_customer_name(text),
            "account_id": self._extract_account_id(text),
            "product_name": self._extract_product_name(text),
            "environment": self._extract_environment(text, lowered),
            "error_message": self._extract_error_message(text),
            "timestamp_of_issue": self._extract_timestamp(text),
            "steps_to_reproduce": self._extract_steps(text),
            "affected_region": self._extract_region(text, lowered),
            "attachments_referenced": self._extract_attachments(lowered),
        }

        return fields

    def validate(self, fields: Dict[str, FieldValue]) -> List[str]:
        errors: List[str] = []

        account = fields["account_id"].value
        if account and not re.match(r"^[A-Za-z0-9-]{4,}$", account):
            errors.append("account_id format is invalid")
            fields["account_id"].valid = False

        environment = fields["environment"].value
        if environment and environment.lower() not in ALLOWED_ENVIRONMENTS:
            errors.append("environment must be one of Prod/Staging/Dev")
            fields["environment"].valid = False

        region = fields["affected_region"].value
        if region and region.lower() not in ALLOWED_REGIONS:
            errors.append("affected_region must be one of NA/EMEA/APAC/LATAM")
            fields["affected_region"].valid = False

        timestamp = fields["timestamp_of_issue"].value
        if timestamp:
            parsed = self._try_parse_datetime(timestamp)
            if not parsed:
                errors.append("timestamp_of_issue is not a valid ISO timestamp")
                fields["timestamp_of_issue"].valid = False

        return errors

    def _extract_customer_name(self, text: str) -> FieldValue:
        match = re.search(r"(?:customer name|name)\s*:\s*([A-Za-z][A-Za-z .'-]{1,60})", text, flags=re.IGNORECASE)
        if not match:
            return FieldValue(value=None, confidence=0.0, valid=True, source="none")
        return FieldValue(value=match.group(1).strip(), confidence=0.92, valid=True, source="pattern")

    def _extract_account_id(self, text: str) -> FieldValue:
        labeled = re.search(
            r"account\s*id\s*[:#-]?\s*([^\s\n]+)",
            text,
            flags=re.IGNORECASE,
        )
        if labeled:
            return FieldValue(value=labeled.group(1).strip(), confidence=0.9, valid=True, source="pattern")

        unlabeled = re.search(r"\bACCT-[A-Za-z0-9-]{4,}\b", text)
        if unlabeled:
            return FieldValue(value=unlabeled.group(0).strip(), confidence=0.72, valid=True, source="heuristic")

        return FieldValue(value=None, confidence=0.0, valid=True, source="none")

    def _extract_product_name(self, text: str) -> FieldValue:
        match = re.search(r"(?:product|service)\s*:\s*([A-Za-z0-9 _.-]{2,80})", text, flags=re.IGNORECASE)
        if not match:
            return FieldValue(value=None, confidence=0.0, valid=True, source="none")
        return FieldValue(value=match.group(1).strip(), confidence=0.9, valid=True, source="pattern")

    def _extract_environment(self, text: str, lowered_text: str) -> FieldValue:
        labeled = re.search(r"environment\s*:\s*([^\n]+)", text, flags=re.IGNORECASE)
        if labeled:
            raw = labeled.group(1).strip()
            canonical = self._canonical_environment(raw)
            if canonical:
                return FieldValue(value=canonical, confidence=0.9, valid=True, source="pattern")
            return FieldValue(value=raw, confidence=0.75, valid=True, source="pattern")

        canonical_from_keywords = self._canonical_environment(lowered_text)
        if canonical_from_keywords:
            return FieldValue(value=canonical_from_keywords, confidence=0.85, valid=True, source="keyword")

        return FieldValue(value=None, confidence=0.0, valid=True, source="none")

    def _canonical_environment(self, text: str) -> str | None:
        lowered = text.lower()
        if "production" in lowered or lowered.strip() == "prod":
            return "Prod"
        if "staging" in lowered or lowered.strip() == "stage":
            return "Staging"
        if "development" in lowered or lowered.strip() == "dev":
            return "Dev"
        return None

    def _extract_error_message(self, text: str) -> FieldValue:
        labeled = re.search(r"(?:error(?: message)?|exception)\s*:\s*(.+?)(?:\n|$)", text, flags=re.IGNORECASE)
        if labeled:
            return FieldValue(value=labeled.group(1).strip(), confidence=0.9, valid=True, source="pattern")

        generic = re.search(r"\b(?:error|failed|exception|timeout)\b.{0,100}", text, flags=re.IGNORECASE)
        if generic:
            return FieldValue(value=generic.group(0).strip(), confidence=0.65, valid=True, source="heuristic")

        return FieldValue(value=None, confidence=0.0, valid=True, source="none")

    def _extract_timestamp(self, text: str) -> FieldValue:
        labeled = re.search(r"timestamp\s*:\s*([^\n]+)", text, flags=re.IGNORECASE)
        if labeled:
            return FieldValue(value=labeled.group(1).strip(), confidence=0.88, valid=True, source="pattern")

        match = re.search(
            r"\b(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)\b",
            text,
        )
        if not match:
            return FieldValue(value=None, confidence=0.0, valid=True, source="none")
        return FieldValue(value=match.group(1), confidence=0.93, valid=True, source="pattern")

    def _extract_steps(self, text: str) -> FieldValue:
        match = re.search(
            r"(?:steps to reproduce|steps|repro)\s*:\s*(.+?)(?=\n\w+\s*:|$)",
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if not match:
            return FieldValue(value=None, confidence=0.0, valid=True, source="none")
        value = re.sub(r"\s+", " ", match.group(1)).strip()
        return FieldValue(value=value, confidence=0.88, valid=True, source="pattern")

    def _extract_region(self, text: str, lowered_text: str) -> FieldValue:
        labeled = re.search(r"region\s*:\s*([^\n]+)", text, flags=re.IGNORECASE)
        if labeled:
            raw = labeled.group(1).strip().upper()
            return FieldValue(value=raw, confidence=0.9, valid=True, source="pattern")

        if " north america" in lowered_text:
            return FieldValue(value="NA", confidence=0.85, valid=True, source="keyword")

        return FieldValue(value=None, confidence=0.0, valid=True, source="none")

    def _extract_attachments(self, lowered_text: str) -> FieldValue:
        refs = []
        if "attachment" in lowered_text or "attached" in lowered_text:
            refs.append("attachment_mentioned")
        if ".png" in lowered_text or ".jpg" in lowered_text or "screenshot" in lowered_text:
            refs.append("image_reference")
        if ".log" in lowered_text or ".txt" in lowered_text or ".pdf" in lowered_text:
            refs.append("file_reference")

        if not refs:
            return FieldValue(value=None, confidence=0.0, valid=True, source="none")
        return FieldValue(value=", ".join(sorted(set(refs))), confidence=0.7, valid=True, source="heuristic")

    def _try_parse_datetime(self, value: str) -> bool:
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True
        except ValueError:
            return False

