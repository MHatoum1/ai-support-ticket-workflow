from typing import Dict

from core.completeness import clarification_questions, missing_fields_for_category
from core.extractor import FieldExtractor
from core.requirements import DEFAULT_REQUIRED_FIELDS, REQUIRED_FIELDS_BY_CATEGORY
from models.extraction import ExtractionRequest, ExtractionResult


class FieldExtractionService:
    def __init__(self) -> None:
        self._extractor = FieldExtractor()
        self._required_mapping: Dict[str, list[str]] = {
            **REQUIRED_FIELDS_BY_CATEGORY,
            "_default": DEFAULT_REQUIRED_FIELDS,
        }

    def process(self, request: ExtractionRequest) -> ExtractionResult:
        extracted = self._extractor.extract(request.subject, request.description)
        validation_errors = self._extractor.validate(extracted)

        value_map = {key: field.value for key, field in extracted.items()}
        missing = missing_fields_for_category(request.category, self._required_mapping, value_map)
        questions = clarification_questions(missing)

        confidences = [field.confidence for field in extracted.values() if field.value]
        avg_conf = round(sum(confidences) / len(confidences), 2) if confidences else 0.0

        payload = {
            "ticket_id": request.ticket_id,
            "category": request.category,
            "extracted_fields": {
                key: {
                    "value": field.value,
                    "confidence": field.confidence,
                    "valid": field.valid,
                    "source": field.source,
                }
                for key, field in extracted.items()
            },
            "missing_fields": missing,
            "missing_fields_summary": (
                "All required fields present" if not missing else f"Missing {len(missing)} required fields"
            ),
            "clarification_questions": questions,
            "validation_errors": validation_errors,
            "extraction_confidence": avg_conf,
        }

        return ExtractionResult(
            ticket_id=request.ticket_id,
            extracted_fields=extracted,
            missing_fields=missing,
            clarification_questions=questions,
            validation_errors=validation_errors,
            extraction_confidence=avg_conf,
            agent_payload=payload,
        )

