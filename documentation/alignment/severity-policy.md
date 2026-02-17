# Severity Policy (Draft)

## Severity Levels
| Severity | Business Impact | Expected Action |
|---|---|---|
| Low | Minor inconvenience, workaround exists, no SLA risk | Standard queue |
| Medium | Functional degradation affecting one customer/team | Prioritized within standard SLA |
| High | Major functionality loss, production impact, multiple users | Fast-track queue + engineering visibility |
| Critical | Outage/security incident/widespread production impact | Immediate escalation + on-call paging |

## Input Signals
- Customer tier (`Enterprise`, `Business`, `Standard`)
- Impact scope (`single user`, `team`, `multiple customers`, `global`)
- Environment (`Dev`, `Staging`, `Prod`)
- Outage indicators (service down, widespread errors, monitoring alerts)
- Urgency language ("urgent", "blocked", "production down")

## Rule Framework
- Any confirmed outage in production -> `Critical`.
- Any security incident indicator -> at least `High`, often `Critical`.
- Enterprise customer + production block -> minimum `High`.
- Single-user non-production issue with workaround -> `Low` or `Medium`.

## Output Requirements
- Always return: `Severity`, `Confidence`, `Rationale`.
- If confidence < 0.70, force human verification.

## Escalation Triggers
- `Critical`: immediate P1 queue + on-call notification.
- `High` with outage signals: notify incident channel.

