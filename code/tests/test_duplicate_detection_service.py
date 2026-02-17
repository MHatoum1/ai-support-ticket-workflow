from models.duplicate import DuplicateFeedback, DuplicateTicket
from services.duplicate_detection_service import DuplicateDetectionService
from storage import InMemoryStorage


def test_semantic_similarity_index_and_top_k_retrieval() -> None:
    service = DuplicateDetectionService(link_threshold=0.35, merge_threshold=0.6, storage=InMemoryStorage())
    service.index_tickets(
        [
            DuplicateTicket(
                ticket_id="H-100",
                subject="Payment API timeout in production",
                description="Users see timeout when calling charge endpoint",
            ),
            DuplicateTicket(
                ticket_id="H-101",
                subject="Login MFA issue",
                description="MFA codes not accepted for some users",
            ),
            DuplicateTicket(
                ticket_id="H-102",
                subject="Payment endpoint failing",
                description="Production charge API fails with timeout error",
            ),
        ]
    )

    result = service.find_duplicates(
        DuplicateTicket(
            ticket_id="N-1",
            subject="Prod payment timeout",
            description="Charge API timeout for customers in production",
        ),
        top_k=2,
    )

    assert len(result.candidates) == 2
    assert result.candidates[0].ticket_id in {"H-100", "H-102"}
    assert result.candidates[0].similarity_score >= result.candidates[1].similarity_score


def test_similarity_score_and_recommendation_thresholds() -> None:
    service = DuplicateDetectionService(link_threshold=0.30, merge_threshold=0.55, storage=InMemoryStorage())
    service.index_ticket(
        DuplicateTicket(
            ticket_id="H-200",
            subject="Webhook signature validation error",
            description="Webhook callback rejected due to signature mismatch",
        )
    )

    result = service.find_duplicates(
        DuplicateTicket(
            ticket_id="N-2",
            subject="Webhook signature mismatch",
            description="Callback validation rejected because signature invalid",
        ),
        top_k=1,
    )

    assert len(result.candidates) == 1
    candidate = result.candidates[0]
    assert 0.0 <= candidate.base_score <= 1.0
    assert candidate.recommendation in {"none", "link", "merge"}
    assert "base_score=" in candidate.rationale
    assert "thresholds(" in candidate.rationale


def test_merge_and_link_threshold_actions() -> None:
    service = DuplicateDetectionService(link_threshold=0.40, merge_threshold=0.75, storage=InMemoryStorage())
    service.index_tickets(
        [
            DuplicateTicket(
                ticket_id="H-300",
                subject="Database outage production",
                description="Primary DB down and all writes failing",
            ),
            DuplicateTicket(
                ticket_id="H-301",
                subject="Question about billing invoice",
                description="How to download last invoice",
            ),
        ]
    )

    near_identical = service.find_duplicates(
        DuplicateTicket(
            ticket_id="N-3",
            subject="Database outage production",
            description="Primary DB down and all writes failing",
        ),
        top_k=1,
    )
    assert near_identical.candidates[0].recommendation == "merge"

    weak_match = service.find_duplicates(
        DuplicateTicket(
            ticket_id="N-4",
            subject="General question",
            description="Need help with settings",
        ),
        top_k=1,
    )
    assert weak_match.candidates[0].recommendation in {"none", "link"}


def test_feedback_loop_adjusts_similarity_scores() -> None:
    service = DuplicateDetectionService(link_threshold=0.35, merge_threshold=0.8, storage=InMemoryStorage())
    service.index_ticket(
        DuplicateTicket(
            ticket_id="H-400",
            subject="Export report timeout",
            description="CSV export times out for large datasets",
        )
    )

    query = DuplicateTicket(
        ticket_id="N-5",
        subject="Report export timeout",
        description="Large report export times out",
    )

    before = service.find_duplicates(query, top_k=1).candidates[0].similarity_score

    service.record_feedback(
        feedback=DuplicateFeedback(
            ticket_id="N-5",
            candidate_ticket_id="H-400",
            decision="confirm_duplicate",
            actor="agent_1",
        )
    )
    after_confirm = service.find_duplicates(query, top_k=1).candidates[0].similarity_score

    service.record_feedback(
        feedback=DuplicateFeedback(
            ticket_id="N-5",
            candidate_ticket_id="H-400",
            decision="reject_duplicate",
            actor="agent_2",
        )
    )
    after_reject = service.find_duplicates(query, top_k=1).candidates[0].similarity_score

    assert after_confirm >= before
    assert after_reject <= after_confirm
    assert len(service.get_feedback_log()) == 2
