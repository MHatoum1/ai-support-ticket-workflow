from core.severity import classify_severity


def test_severity_critical_for_outage_signal() -> None:
    severity, conf, rationale, signals = classify_severity(
        subject="Service Down",
        description="Production down for all users",
        customer_tier="Business",
        environment="Prod",
        outage_signal=True,
    )
    assert severity == "Critical"
    assert conf >= 0.9
    assert "outage_signal" in signals
    assert "outage" in rationale.lower() or "production" in rationale.lower()


def test_severity_high_for_security_indicator() -> None:
    severity, conf, rationale, signals = classify_severity(
        subject="Unauthorized access",
        description="Possible security issue detected",
        customer_tier="Standard",
        environment="Prod",
        outage_signal=False,
    )
    assert severity == "High"
    assert conf >= 0.8
    assert "security_indicator" in signals


def test_severity_low_for_non_prod_minor_issue() -> None:
    severity, conf, rationale, signals = classify_severity(
        subject="Minor UI bug",
        description="Cosmetic issue in staging",
        customer_tier="Standard",
        environment="Staging",
        outage_signal=False,
    )
    assert severity == "Low"
    assert conf >= 0.6
    assert "prod_environment" not in signals
