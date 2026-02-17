TEAM_BY_CATEGORY = {
    "Billing": "Billing Support",
    "Technical Issue": "Platform Engineering Support",
    "Account Access": "Identity & Access Team",
    "Feature Request": "Product Operations",
    "Data/Reporting": "Data Platform Support",
    "Integration/API": "Integrations Team",
    "Security/Compliance": "Security Operations",
    "General Inquiry": "Customer Support",
}

REGION_SUFFIX = {
    "NA": "NA",
    "EMEA": "EMEA",
    "APAC": "APAC",
}

PRIORITY_BY_SEVERITY = {
    "Critical": "P1",
    "High": "P2",
    "Medium": "P3",
    "Low": "P4",
}

PRIORITY_ORDER = {
    "P1": 1,
    "P2": 2,
    "P3": 3,
    "P4": 4,
}

VALID_PRIORITIES = set(PRIORITY_ORDER.keys())


def base_team_for(category: str, region: str) -> str:
    team = TEAM_BY_CATEGORY.get(category, TEAM_BY_CATEGORY["General Inquiry"])
    suffix = REGION_SUFFIX.get(region.upper(), "Global")
    return f"{team} ({suffix})"


def priority_for(severity: str, sla_tier: str) -> str:
    priority = PRIORITY_BY_SEVERITY.get(severity, "P4")

    # Enterprise/Business tiers get one-level faster queue when possible.
    if sla_tier.lower() in {"enterprise", "business"}:
        if priority == "P4":
            return "P3"
        if priority == "P3":
            return "P2"
        if priority == "P2":
            return "P1"
    return priority


def escalation_for(severity: str, outage_signal: bool, category: str) -> tuple[bool, bool, list[str]]:
    rationale: list[str] = []
    escalation_required = False
    on_call_notified = False

    if severity == "Critical":
        escalation_required = True
        on_call_notified = True
        rationale.append("critical severity triggers escalation")

    if outage_signal:
        escalation_required = True
        on_call_notified = True
        rationale.append("outage signal triggers on-call notification")

    if category == "Security/Compliance" and severity in {"High", "Critical"}:
        escalation_required = True
        rationale.append("security ticket at high severity requires escalation")

    return escalation_required, on_call_notified, rationale
