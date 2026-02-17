STYLE_GUIDE = {
    "tone": "empathetic, concise, factual",
    "must_include": [
        "acknowledge_issue",
        "reference_context",
        "next_steps",
    ],
    "must_avoid": [
        "blame_language",
        "vague_promises",
        "legal_commitments",
    ],
}

PROHIBITED_PATTERNS = [
    "we guarantee",
    "we will definitely",
    "100% fixed",
    "permanently resolved right now",
]

DISCLAIMER_BY_SEVERITY = {
    "Critical": "We are actively investigating with high priority and will provide updates as we confirm facts.",
    "High": "We are prioritizing this issue and will share confirmed updates as soon as possible.",
}

DISCLAIMER_BY_CATEGORY = {
    "Security/Compliance": "For security reasons, we will only share verified details through approved channels.",
}


def compliance_flags_for_text(text: str) -> list[str]:
    lowered = text.lower()
    flags: list[str] = []
    for pattern in PROHIBITED_PATTERNS:
        if pattern in lowered:
            flags.append(f"prohibited_phrase:{pattern}")
    return flags


def safe_commitment_line() -> str:
    return "We will continue investigation and share verified findings with next update timing."
