from typing import List

from models.workflow import IncidentRecord, RolloutState


class RolloutService:
    STAGES = ["pilot", "limited", "full"]

    def __init__(self) -> None:
        self._state = RolloutState(current_stage="pilot", history=["pilot"])
        self._incidents: List[IncidentRecord] = []

    def current_state(self) -> RolloutState:
        return RolloutState(current_stage=self._state.current_stage, history=self._state.history.copy())

    def promote(self, kpi_improvement: bool, sev1_regressions: int) -> RolloutState:
        if not kpi_improvement or sev1_regressions > 0:
            raise ValueError("promotion blocked: KPI improvement required and Sev-1 regressions must be zero")

        idx = self.STAGES.index(self._state.current_stage)
        if idx < len(self.STAGES) - 1:
            self._state.current_stage = self.STAGES[idx + 1]
            self._state.history.append(self._state.current_stage)
        return self.current_state()

    def rollback(self, incident_id: str, reason: str, sev_level: str = "Sev-1") -> RolloutState:
        current = self._state.current_stage
        idx = self.STAGES.index(current)
        fallback = self.STAGES[max(0, idx - 1)]

        incident = IncidentRecord(
            incident_id=incident_id,
            stage=current,
            reason=reason,
            sev_level=sev_level,
            actions=[
                "halt rollout",
                "notify on-call",
                "switch traffic to previous stable stage",
                "start incident triage",
            ],
        )
        self._incidents.append(incident)

        self._state.current_stage = fallback
        self._state.history.append(f"rollback->{fallback}")
        return self.current_state()

    def get_incidents(self) -> List[IncidentRecord]:
        return self._incidents.copy()
