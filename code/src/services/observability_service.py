from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Dict, List

from core.observability_utils import average, percentile
from models.observability import (
    AlertEvent,
    CorrectionEvent,
    DashboardSnapshot,
    DecisionAuditRecord,
    DeletionResult,
    RetentionResult,
)


class ObservabilityService:
    def __init__(
        self,
        latency_p95_threshold_ms: int = 5000,
        error_rate_threshold: float = 0.05,
        drift_threshold: float = 0.12,
    ) -> None:
        self._latency_p95_threshold_ms = latency_p95_threshold_ms
        self._error_rate_threshold = error_rate_threshold
        self._drift_threshold = drift_threshold

        self._decision_log: List[DecisionAuditRecord] = []
        self._correction_log: List[CorrectionEvent] = []
        self._alert_log: List[AlertEvent] = []

    def record_decision(
        self,
        ticket_id: str,
        decision_type: str,
        model_version: str,
        confidence: float,
        rationale: str,
        latency_ms: int,
        error: bool = False,
        timestamp: datetime | None = None,
    ) -> DecisionAuditRecord:
        record = DecisionAuditRecord(
            ticket_id=ticket_id,
            decision_type=decision_type,
            model_version=model_version,
            confidence=confidence,
            rationale=rationale,
            latency_ms=latency_ms,
            error=error,
            timestamp=timestamp or datetime.now(timezone.utc),
        )
        self._decision_log.append(record)
        return record

    def record_correction(
        self,
        ticket_id: str,
        field_name: str,
        old_value: str,
        new_value: str,
        actor: str,
        reason: str,
        timestamp: datetime | None = None,
    ) -> CorrectionEvent:
        event = CorrectionEvent(
            ticket_id=ticket_id,
            field_name=field_name,
            old_value=old_value,
            new_value=new_value,
            actor=actor,
            reason=reason,
            timestamp=timestamp or datetime.now(timezone.utc),
        )
        self._correction_log.append(event)
        return event

    def get_decision_log(self) -> List[DecisionAuditRecord]:
        return self._decision_log.copy()

    def get_correction_log(self) -> List[CorrectionEvent]:
        return self._correction_log.copy()

    def get_alert_log(self) -> List[AlertEvent]:
        return self._alert_log.copy()

    def build_dashboard(self, window_days: int = 30, now: datetime | None = None) -> DashboardSnapshot:
        now_ts = now or datetime.now(timezone.utc)
        window_start = now_ts - timedelta(days=window_days)
        records = [r for r in self._decision_log if r.timestamp >= window_start]

        latencies = [r.latency_ms for r in records]
        confidences = [r.confidence for r in records]

        kpis = {
            "volume": float(len(records)),
            "error_rate": average([1.0 if r.error else 0.0 for r in records]),
            "avg_latency_ms": average(latencies),
            "p95_latency_ms": percentile(latencies, 95),
            "avg_confidence": average(confidences),
            "correction_count": float(len([c for c in self._correction_log if c.timestamp >= window_start])),
        }

        by_day_conf: Dict[str, List[float]] = defaultdict(list)
        by_day_count: Dict[str, int] = defaultdict(int)
        model_versions: Dict[str, int] = defaultdict(int)

        for record in records:
            day_key = record.timestamp.strftime("%Y-%m-%d")
            by_day_conf[day_key].append(record.confidence)
            by_day_count[day_key] += 1
            model_versions[record.model_version] += 1

        model_quality_trends = [
            {"date": day, "avg_confidence": round(average(vals), 4)}
            for day, vals in sorted(by_day_conf.items())
        ]
        throughput_trends = [
            {"date": day, "volume": count}
            for day, count in sorted(by_day_count.items())
        ]

        return DashboardSnapshot(
            kpis=kpis,
            model_quality_trends=model_quality_trends,
            throughput_trends=throughput_trends,
            model_version_breakdown=dict(model_versions),
        )

    def evaluate_alerts(self, now: datetime | None = None) -> List[AlertEvent]:
        now_ts = now or datetime.now(timezone.utc)
        dashboard = self.build_dashboard(window_days=7, now=now_ts)
        alerts: List[AlertEvent] = []

        p95_latency = dashboard.kpis["p95_latency_ms"]
        if p95_latency > self._latency_p95_threshold_ms:
            alerts.append(
                AlertEvent(
                    alert_type="latency",
                    severity="high",
                    message="p95 latency exceeded threshold",
                    metric_value=p95_latency,
                    threshold=float(self._latency_p95_threshold_ms),
                    timestamp=now_ts,
                )
            )

        error_rate = dashboard.kpis["error_rate"]
        if error_rate > self._error_rate_threshold:
            alerts.append(
                AlertEvent(
                    alert_type="error_rate",
                    severity="high",
                    message="error rate exceeded threshold",
                    metric_value=error_rate,
                    threshold=self._error_rate_threshold,
                    timestamp=now_ts,
                )
            )

        drift_value = self._compute_confidence_drift(now_ts)
        if drift_value > self._drift_threshold:
            alerts.append(
                AlertEvent(
                    alert_type="model_drift",
                    severity="medium",
                    message="confidence drift exceeded threshold",
                    metric_value=drift_value,
                    threshold=self._drift_threshold,
                    timestamp=now_ts,
                )
            )

        self._alert_log.extend(alerts)
        return alerts

    def apply_retention_policy(self, retain_days: int, now: datetime | None = None) -> RetentionResult:
        now_ts = now or datetime.now(timezone.utc)
        cutoff = now_ts - timedelta(days=retain_days)

        before_decisions = len(self._decision_log)
        before_corrections = len(self._correction_log)

        self._decision_log = [r for r in self._decision_log if r.timestamp >= cutoff]
        self._correction_log = [c for c in self._correction_log if c.timestamp >= cutoff]

        return RetentionResult(
            removed_decisions=before_decisions - len(self._decision_log),
            removed_corrections=before_corrections - len(self._correction_log),
        )

    def delete_ticket_data(self, ticket_id: str) -> DeletionResult:
        before_decisions = len(self._decision_log)
        before_corrections = len(self._correction_log)

        self._decision_log = [r for r in self._decision_log if r.ticket_id != ticket_id]
        self._correction_log = [c for c in self._correction_log if c.ticket_id != ticket_id]

        return DeletionResult(
            removed_decisions=before_decisions - len(self._decision_log),
            removed_corrections=before_corrections - len(self._correction_log),
            ticket_id=ticket_id,
        )

    def _compute_confidence_drift(self, now_ts: datetime) -> float:
        recent_start = now_ts - timedelta(days=7)
        baseline_start = now_ts - timedelta(days=30)

        recent = [r.confidence for r in self._decision_log if r.timestamp >= recent_start]
        baseline = [
            r.confidence
            for r in self._decision_log
            if baseline_start <= r.timestamp < recent_start
        ]

        if not recent or not baseline:
            return 0.0

        return abs(average(recent) - average(baseline))
