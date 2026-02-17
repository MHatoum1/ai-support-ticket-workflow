import pytest

from services.rollout_service import RolloutService


def test_phased_rollout_progression_pilot_to_full() -> None:
    svc = RolloutService()
    assert svc.current_state().current_stage == "pilot"

    stage1 = svc.promote(kpi_improvement=True, sev1_regressions=0)
    assert stage1.current_stage == "limited"

    stage2 = svc.promote(kpi_improvement=True, sev1_regressions=0)
    assert stage2.current_stage == "full"


def test_rollout_promotion_blocked_on_regression() -> None:
    svc = RolloutService()

    with pytest.raises(ValueError):
        svc.promote(kpi_improvement=False, sev1_regressions=0)

    with pytest.raises(ValueError):
        svc.promote(kpi_improvement=True, sev1_regressions=1)


def test_rollback_plan_and_incident_playbook() -> None:
    svc = RolloutService()
    svc.promote(kpi_improvement=True, sev1_regressions=0)  # limited

    rolled = svc.rollback(
        incident_id="INC-900",
        reason="Sev-1 latency spike",
        sev_level="Sev-1",
    )

    assert rolled.current_stage == "pilot"
    incidents = svc.get_incidents()
    assert len(incidents) == 1
    assert incidents[0].incident_id == "INC-900"
    assert "halt rollout" in incidents[0].actions
