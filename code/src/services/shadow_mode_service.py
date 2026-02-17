from typing import Dict, List

from models.workflow import ShadowComparisonResult, WorkflowResult


class ShadowModeService:
    def __init__(self, divergence_threshold: float = 0.25) -> None:
        self._divergence_threshold = divergence_threshold
        self._runs: List[ShadowComparisonResult] = []

    def compare(self, primary: WorkflowResult, candidate: WorkflowResult) -> ShadowComparisonResult:
        if primary.ticket_id != candidate.ticket_id:
            raise ValueError("ticket IDs must match for shadow comparison")

        differences: Dict[str, Dict[str, object]] = {}
        checks = {
            "category": (primary.classification.category, candidate.classification.category),
            "severity": (primary.classification.severity, candidate.classification.severity),
            "assigned_team": (primary.routing.assigned_team, candidate.routing.assigned_team),
            "priority_queue": (primary.routing.priority_queue, candidate.routing.priority_queue),
            "missing_fields": (
                sorted(primary.extraction.missing_fields),
                sorted(candidate.extraction.missing_fields),
            ),
        }

        for key, (left, right) in checks.items():
            if left != right:
                differences[key] = {"primary": left, "candidate": right}

        total_checks = float(len(checks))
        divergence_rate = round(len(differences) / total_checks, 4)
        recommended_action = "hold" if divergence_rate > self._divergence_threshold else "proceed"

        result = ShadowComparisonResult(
            ticket_id=primary.ticket_id,
            divergence_rate=divergence_rate,
            differences=differences,
            recommended_action=recommended_action,
        )
        self._runs.append(result)
        return result

    def get_runs(self) -> List[ShadowComparisonResult]:
        return self._runs.copy()
