from typing import Dict, List

from .requirements import FIELD_LABELS


def missing_fields_for_category(category: str, required_mapping: Dict[str, List[str]], extracted_values: Dict[str, str]) -> List[str]:
    required = required_mapping.get(category, required_mapping.get("_default", []))
    missing = []
    for field_name in required:
        if not extracted_values.get(field_name):
            missing.append(field_name)
    return missing


def clarification_questions(missing_fields: List[str]) -> List[str]:
    questions = []
    for field_name in missing_fields:
        label = FIELD_LABELS.get(field_name, field_name.replace("_", " "))
        questions.append(f"Could you provide the {label} for this issue?")
    return questions
