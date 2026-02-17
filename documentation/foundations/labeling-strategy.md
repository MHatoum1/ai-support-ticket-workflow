# Labeled Dataset Strategy

## Label Sets
- Category labels from approved taxonomy.
- Severity labels (`Low`, `Medium`, `High`, `Critical`).
- Entity labels for required field extraction.
- Duplicate/non-duplicate pair labels.

## Sampling Plan
- Start with last 6 months of resolved tickets.
- Stratify by category, severity, region, and customer tier.
- Include edge cases: short tickets, noisy text, multi-issue tickets.

## Quality Controls
- Dual-annotation for 20% of samples.
- Resolve disagreements through adjudication review.
- Track inter-annotator agreement (target >= 0.80 Cohen's kappa).

## Data Splits
- Train: 70%
- Validation: 15%
- Test: 15%
- Keep time-based holdout set for drift checks.

