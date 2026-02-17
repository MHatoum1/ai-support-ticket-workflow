from typing import Dict, List

from .response_policy import DISCLAIMER_BY_CATEGORY, DISCLAIMER_BY_SEVERITY, safe_commitment_line


def build_response_draft(
    category: str,
    severity: str,
    customer_name: str | None,
    extracted_details: Dict[str, str],
    missing_fields: List[str],
    troubleshooting_steps: List[str],
) -> tuple[str, list[str]]:
    disclaimers: list[str] = []

    greeting_name = customer_name if customer_name else "there"
    lines: list[str] = [
        f"Hi {greeting_name},",
        "Thanks for reporting this issue. We understand the impact and are reviewing it now.",
    ]

    context_parts: list[str] = []
    product = extracted_details.get("product_name")
    environment = extracted_details.get("environment")
    error_message = extracted_details.get("error_message")

    if product:
        context_parts.append(f"product: {product}")
    if environment:
        context_parts.append(f"environment: {environment}")
    if error_message:
        context_parts.append(f"error: {error_message}")

    if context_parts:
        lines.append("Context captured: " + "; ".join(context_parts) + ".")

    if troubleshooting_steps:
        lines.append("Suggested checks you can try:")
        for idx, step in enumerate(troubleshooting_steps, start=1):
            lines.append(f"{idx}. {step}")

    if missing_fields:
        labels = ", ".join(missing_fields)
        lines.append(f"To proceed faster, please share: {labels}.")

    sev_disclaimer = DISCLAIMER_BY_SEVERITY.get(severity)
    if sev_disclaimer:
        disclaimers.append(sev_disclaimer)

    cat_disclaimer = DISCLAIMER_BY_CATEGORY.get(category)
    if cat_disclaimer:
        disclaimers.append(cat_disclaimer)

    lines.extend(disclaimers)
    lines.append(safe_commitment_line())
    lines.append("You can reply directly to this ticket and our team will continue from there.")

    return "\n".join(lines), disclaimers


def clarification_snippets(missing_fields: List[str]) -> List[str]:
    snippets: List[str] = []
    for field_name in missing_fields:
        label = field_name.replace("_", " ")
        snippets.append(f"Please provide the {label}.")
    return snippets
