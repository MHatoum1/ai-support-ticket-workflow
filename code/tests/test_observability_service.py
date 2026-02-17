from datetime import datetime, timedelta

from services.observability_service import ObservabilityService


def test_decision_audit_logging_captures_required_fields() -> None:
    svc = ObservabilityService()
    record = svc.record_decision(
        ticket_id="OBS-1",
        decision_type="classification",
        model_version="clf-v1.2.0",
        confidence=0.91,
        rationale="high keyword confidence",
        latency_ms=240,
    )

    assert record.model_version == "clf-v1.2.0"
    assert record.confidence == 0.91
    assert record.rationale == "high keyword confidence"
    assert record.latency_ms == 240
    assert isinstance(record.timestamp, datetime)


def test_dashboard_kpis_and_model_quality_trends() -> None:
    svc = ObservabilityService()
    now = datetime(2026, 2, 16, 12, 0, 0)

    svc.record_decision(
        ticket_id="OBS-2",
        decision_type="classification",
        model_version="clf-v1",
        confidence=0.95,
        rationale="ok",
        latency_ms=200,
        timestamp=now - timedelta(days=2),
    )
    svc.record_decision(
        ticket_id="OBS-3",
        decision_type="routing",
        model_version="route-v1",
        confidence=0.8,
        rationale="rule-based",
        latency_ms=300,
        error=True,
        timestamp=now - timedelta(days=1),
    )

    dash = svc.build_dashboard(window_days=7, now=now)

    assert dash.kpis["volume"] == 2.0
    assert dash.kpis["error_rate"] > 0.0
    assert dash.kpis["p95_latency_ms"] >= 200
    assert len(dash.model_quality_trends) >= 1
    assert "clf-v1" in dash.model_version_breakdown


def test_correction_logging_for_human_edits() -> None:
    svc = ObservabilityService()
    event = svc.record_correction(
        ticket_id="OBS-4",
        field_name="severity",
        old_value="Critical",
        new_value="High",
        actor="agent_55",
        reason="false outage signal",
    )

    assert event.actor == "agent_55"
    assert event.field_name == "severity"
    assert len(svc.get_correction_log()) == 1


def test_alerting_for_latency_error_and_drift() -> None:
    svc = ObservabilityService(latency_p95_threshold_ms=250, error_rate_threshold=0.10, drift_threshold=0.10)
    now = datetime(2026, 2, 16, 12, 0, 0)

    # Baseline confidence period (8-30 days ago)
    for i in range(6):
        svc.record_decision(
            ticket_id=f"B-{i}",
            decision_type="classification",
            model_version="clf-v1",
            confidence=0.95,
            rationale="baseline",
            latency_ms=120,
            timestamp=now - timedelta(days=10 + i),
        )

    # Recent period (last 7 days) with lower confidence, higher latency, and errors
    svc.record_decision(
        ticket_id="R-1",
        decision_type="classification",
        model_version="clf-v2",
        confidence=0.60,
        rationale="recent",
        latency_ms=500,
        error=True,
        timestamp=now - timedelta(days=1),
    )
    svc.record_decision(
        ticket_id="R-2",
        decision_type="routing",
        model_version="route-v2",
        confidence=0.62,
        rationale="recent",
        latency_ms=450,
        error=False,
        timestamp=now - timedelta(days=2),
    )

    alerts = svc.evaluate_alerts(now=now)
    alert_types = {a.alert_type for a in alerts}

    assert "latency" in alert_types
    assert "error_rate" in alert_types
    assert "model_drift" in alert_types


def test_retention_and_ticket_deletion_workflows() -> None:
    svc = ObservabilityService()
    now = datetime(2026, 2, 16, 12, 0, 0)

    svc.record_decision(
        ticket_id="OBS-OLD",
        decision_type="classification",
        model_version="clf-v1",
        confidence=0.9,
        rationale="old",
        latency_ms=100,
        timestamp=now - timedelta(days=60),
    )
    svc.record_decision(
        ticket_id="OBS-NEW",
        decision_type="classification",
        model_version="clf-v1",
        confidence=0.92,
        rationale="new",
        latency_ms=110,
        timestamp=now - timedelta(days=3),
    )
    svc.record_correction(
        ticket_id="OBS-OLD",
        field_name="category",
        old_value="General Inquiry",
        new_value="Technical Issue",
        actor="agent",
        reason="manual correction",
        timestamp=now - timedelta(days=61),
    )

    retention = svc.apply_retention_policy(retain_days=30, now=now)
    assert retention.removed_decisions == 1
    assert retention.removed_corrections == 1

    deletion = svc.delete_ticket_data("OBS-NEW")
    assert deletion.removed_decisions == 1
    assert deletion.ticket_id == "OBS-NEW"
