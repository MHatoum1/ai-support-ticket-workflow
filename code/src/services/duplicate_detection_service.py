import re
from typing import Dict, List, Tuple

from core.duplicate_similarity import SemanticSimilarityIndex
from models.duplicate import (
    DuplicateCandidate,
    DuplicateFeedback,
    DuplicateQueryResult,
    DuplicateTicket,
)
from storage import StorageInterface, get_storage


class DuplicateDetectionService:
    def __init__(
        self,
        link_threshold: float = 0.75,
        merge_threshold: float = 0.9,
        storage: StorageInterface | None = None,
    ) -> None:
        self._storage = storage or get_storage()
        self._index = SemanticSimilarityIndex()
        self._tickets: Dict[str, DuplicateTicket] = {}
        self._feedback_stats: Dict[str, Dict[str, int]] = {}
        self._feedback_log: List[DuplicateFeedback] = []
        self._link_threshold = link_threshold
        self._merge_threshold = merge_threshold

        for payload in self._storage.list_historical_tickets():
            ticket = DuplicateTicket(
                ticket_id=payload["ticket_id"],
                subject=payload.get("subject", ""),
                description=payload.get("description", ""),
                metadata=payload.get("metadata", {}),
            )
            self._tickets[ticket.ticket_id] = ticket
            self._index.add(ticket.ticket_id, self._ticket_text(ticket))

        for payload in self._storage.list_duplicate_feedback():
            feedback = DuplicateFeedback(
                ticket_id=payload["ticket_id"],
                candidate_ticket_id=payload["candidate_ticket_id"],
                decision=payload["decision"],
                actor=payload.get("actor", "agent"),
                reason=payload.get("reason"),
            )
            self._feedback_log.append(feedback)
            stats = self._feedback_stats.setdefault(feedback.candidate_ticket_id, {"confirm": 0, "reject": 0})
            if feedback.decision == "confirm_duplicate":
                stats["confirm"] += 1
            elif feedback.decision == "reject_duplicate":
                stats["reject"] += 1

    def index_ticket(self, ticket: DuplicateTicket) -> None:
        text = self._ticket_text(ticket)
        self._tickets[ticket.ticket_id] = ticket
        self._index.add(ticket.ticket_id, text)
        self._storage.save_historical_ticket(
            {
                "ticket_id": ticket.ticket_id,
                "subject": ticket.subject,
                "description": ticket.description,
                "metadata": ticket.metadata,
            }
        )

    def index_tickets(self, tickets: List[DuplicateTicket]) -> None:
        for ticket in tickets:
            self.index_ticket(ticket)

    def find_duplicates(self, ticket: DuplicateTicket, top_k: int = 5) -> DuplicateQueryResult:
        query_text = self._ticket_text(ticket)
        scored = self._index.query(query_text, top_k=top_k, exclude_ticket_id=ticket.ticket_id)

        candidates: List[DuplicateCandidate] = []
        for candidate_ticket_id, base_score in scored:
            candidate_ticket = self._tickets.get(candidate_ticket_id)
            adjusted_score = self._apply_feedback_adjustment(candidate_ticket_id, base_score)
            structured_boost, reasons = self._structured_boost(ticket, candidate_ticket)
            adjusted_score = max(0.0, min(1.0, adjusted_score + structured_boost))
            recommendation = self._recommendation_for_score(adjusted_score)
            reason_text = ", ".join(reasons) if reasons else "no structured match reasons"
            rationale = (
                f"base_score={base_score:.4f}, adjusted_score={adjusted_score:.4f}, "
                f"thresholds(link={self._link_threshold:.2f}, merge={self._merge_threshold:.2f}), "
                f"reasons={reason_text}"
            )
            candidates.append(
                DuplicateCandidate(
                    ticket_id=candidate_ticket_id,
                    base_score=round(base_score, 4),
                    similarity_score=round(adjusted_score, 4),
                    recommendation=recommendation,
                    rationale=rationale,
                    details={
                        "subject": candidate_ticket.subject if candidate_ticket else "",
                        "description": candidate_ticket.description if candidate_ticket else "",
                        "metadata": dict(candidate_ticket.metadata) if candidate_ticket else {},
                    },
                )
            )

        return DuplicateQueryResult(ticket_id=ticket.ticket_id, candidates=candidates)

    def record_feedback(self, feedback: DuplicateFeedback) -> None:
        if feedback.decision not in {"confirm_duplicate", "reject_duplicate"}:
            raise ValueError("feedback decision must be 'confirm_duplicate' or 'reject_duplicate'")

        stats = self._feedback_stats.setdefault(feedback.candidate_ticket_id, {"confirm": 0, "reject": 0})
        if feedback.decision == "confirm_duplicate":
            stats["confirm"] += 1
        else:
            stats["reject"] += 1

        self._feedback_log.append(feedback)
        self._storage.save_duplicate_feedback(
            {
                "ticket_id": feedback.ticket_id,
                "candidate_ticket_id": feedback.candidate_ticket_id,
                "decision": feedback.decision,
                "actor": feedback.actor,
                "reason": feedback.reason,
            }
        )

    def get_feedback_log(self) -> List[DuplicateFeedback]:
        return self._feedback_log.copy()

    def _ticket_text(self, ticket: DuplicateTicket) -> str:
        return f"{ticket.subject}\n{ticket.description}"

    def _recommendation_for_score(self, score: float) -> str:
        if score >= self._merge_threshold:
            return "merge"
        if score >= self._link_threshold:
            return "link"
        return "none"

    def _apply_feedback_adjustment(self, candidate_ticket_id: str, base_score: float) -> float:
        stats = self._feedback_stats.get(candidate_ticket_id, {"confirm": 0, "reject": 0})
        boost = min(0.03 * stats["confirm"], 0.12)
        penalty = min(0.03 * stats["reject"], 0.12)
        adjusted = max(0.0, min(1.0, base_score + boost - penalty))
        return adjusted

    def _structured_boost(self, query: DuplicateTicket, candidate: DuplicateTicket | None) -> Tuple[float, List[str]]:
        if candidate is None:
            return 0.0, []

        boost = 0.0
        reasons: List[str] = []

        query_username = self._extract_username(self._ticket_text(query))
        candidate_username = self._extract_username(self._ticket_text(candidate))
        if query_username and candidate_username and query_username == candidate_username:
            boost += 0.35
            reasons.append("same username")

        q_meta = query.metadata or {}
        c_meta = candidate.metadata or {}

        if q_meta.get("account_id") and q_meta.get("account_id") == c_meta.get("account_id"):
            boost += 0.28
            reasons.append("same account_id")

        if q_meta.get("environment") and q_meta.get("environment") == c_meta.get("environment"):
            boost += 0.05
            reasons.append("same environment")

        if q_meta.get("region") and q_meta.get("region") == c_meta.get("region"):
            boost += 0.03
            reasons.append("same region")

        if q_meta.get("category") and q_meta.get("category") == c_meta.get("category"):
            boost += 0.04
            reasons.append("same category")

        return boost, reasons

    def _extract_username(self, text: str) -> str | None:
        match = re.search(r"username\s*[:=]?\s*([a-zA-Z0-9_.-]{3,})", text, flags=re.IGNORECASE)
        if not match:
            return None
        return match.group(1).lower()
