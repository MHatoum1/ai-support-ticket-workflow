from typing import List, Tuple


def classify_severity(
    subject: str,
    description: str,
    customer_tier: str,
    environment: str,
    outage_signal: bool,
) -> Tuple[str, float, str, List[str]]:
    text = f"{subject} {description}".lower()
    signals: List[str] = []

    critical_markers = ["outage", "down", "production down", "cannot access service"]
    high_markers = ["urgent", "blocked", "major", "impacting users"]

    if outage_signal:
        signals.append("outage_signal")

    if any(marker in text for marker in critical_markers):
        signals.append("critical_language")

    if any(marker in text for marker in high_markers):
        signals.append("urgent_language")

    if environment.lower() == "prod":
        signals.append("prod_environment")

    if customer_tier.lower() == "enterprise":
        signals.append("enterprise_tier")

    if "security" in text or "unauthorized" in text:
        signals.append("security_indicator")

    if "outage_signal" in signals or "critical_language" in signals:
        return "Critical", 0.95, "Production outage indicators detected", signals

    if "security_indicator" in signals:
        return "High", 0.9, "Security risk indicators detected", signals

    if "urgent_language" in signals and "prod_environment" in signals:
        return "High", 0.86, "Urgent production-impact language detected", signals

    if "enterprise_tier" in signals and "prod_environment" in signals:
        return "High", 0.8, "Enterprise customer impacted in production", signals

    if "prod_environment" in signals:
        return "Medium", 0.72, "Issue appears in production", signals

    return "Low", 0.68, "Limited impact based on available context", signals
