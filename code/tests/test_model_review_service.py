from datetime import datetime

from services.model_review_service import ModelReviewService


def test_monthly_model_review_cadence() -> None:
    svc = ModelReviewService()
    last_review = datetime(2026, 2, 1, 9, 0, 0)

    next_review = svc.next_review_date(last_review)
    assert (next_review - last_review).days == 30


def test_retraining_decision_logic_and_recording() -> None:
    svc = ModelReviewService(retrain_drop_threshold=0.03)

    baseline = {"accuracy": 0.92}
    current = {"accuracy": 0.87}
    retrain = svc.should_retrain(baseline, current)
    assert retrain is True

    review = svc.record_review(
        model_version="classification-v2",
        review_date=datetime(2026, 2, 16, 10, 0, 0),
        metrics=current,
        retrain_required=retrain,
        action_items=["prepare new labeled batch", "run retraining job"],
    )

    assert review.model_version == "classification-v2"
    assert review.retrain_required is True
    assert len(svc.get_reviews()) == 1
