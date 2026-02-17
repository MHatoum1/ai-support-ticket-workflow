from datetime import datetime, timedelta
from typing import Dict, List

from models.workflow import ModelReviewRecord


class ModelReviewService:
    def __init__(self, retrain_drop_threshold: float = 0.03) -> None:
        self._retrain_drop_threshold = retrain_drop_threshold
        self._reviews: List[ModelReviewRecord] = []

    def next_review_date(self, last_review_date: datetime) -> datetime:
        # Approximate monthly cadence with +30 days.
        return last_review_date + timedelta(days=30)

    def should_retrain(self, baseline_metrics: Dict[str, float], current_metrics: Dict[str, float]) -> bool:
        baseline_acc = baseline_metrics.get("accuracy", 0.0)
        current_acc = current_metrics.get("accuracy", 0.0)
        drop = baseline_acc - current_acc
        return drop >= self._retrain_drop_threshold

    def record_review(
        self,
        model_version: str,
        review_date: datetime,
        metrics: Dict[str, float],
        retrain_required: bool,
        action_items: List[str],
    ) -> ModelReviewRecord:
        record = ModelReviewRecord(
            model_version=model_version,
            review_date=review_date,
            metrics=metrics,
            retrain_required=retrain_required,
            action_items=action_items,
        )
        self._reviews.append(record)
        return record

    def get_reviews(self) -> List[ModelReviewRecord]:
        return self._reviews.copy()
