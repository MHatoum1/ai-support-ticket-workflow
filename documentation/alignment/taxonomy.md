# Ticket Taxonomy (Draft)

## Objectives
- Keep labels mutually understandable for agents.
- Minimize overlap between categories.
- Support direct routing ownership.

## Category Set
| Category | Definition | Typical Signals | Default Team |
|---|---|---|---|
| Billing | Charges, invoices, refunds, payment failures | "charged twice", "invoice", "refund" | Billing Support |
| Technical Issue | Product not functioning as expected | errors, crashes, timeouts | Platform/Engineering Support |
| Account Access | Login, MFA, lockout, password reset, permissions | "cannot log in", "access denied" | Identity & Access Support |
| Feature Request | Requested enhancement/new capability | "please add", "would like" | Product Operations |
| Data/Reporting | Missing, incorrect, delayed, or export/report issues | "report wrong", "data mismatch" | Data Support |
| Integration/API | Webhook/API auth, schema, rate limit, SDK issues | "401", "webhook failed" | Integrations Support |
| Security/Compliance | Privacy/security concern, suspicious activity | "breach", "privacy", "unauthorized" | Security Operations |
| General Inquiry | Questions that do not map cleanly above | "how do I", "where can I" | Customer Support |

## Category Rules
- Primary category must be exactly one label.
- Multi-topic tickets use the highest operational impact topic.
- Low-confidence classifications are sent to manual triage; do not auto-label as `General Inquiry`.

## Confidence Thresholds (Initial)
- `>= 0.85`: auto-accept category.
- `0.65 to 0.84`: suggest category and require review queue.
- `< 0.65`: route to manual triage queue.

## Notes
- `General Inquiry` is a valid semantic class, not a confidence fallback.
- Human override remains available at all confidence levels.

