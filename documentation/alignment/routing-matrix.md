# Routing Matrix (Draft)

## Routing Inputs
- Category
- Severity
- Region (NA, EMEA, APAC)
- SLA plan/tier

## Team Ownership
| Category | Primary Team | Secondary Team |
|---|---|---|
| Billing | Billing Support | Finance Ops |
| Technical Issue | Platform Engineering Support | Product Engineering |
| Account Access | Identity & Access Team | Security Operations |
| Feature Request | Product Operations | Product Management |
| Data/Reporting | Data Platform Support | Analytics Engineering |
| Integration/API | Integrations Team | Developer Experience |
| Security/Compliance | Security Operations | Legal/Compliance |
| General Inquiry | Customer Support | Operations Triage |

## Priority Queue Mapping
| Severity | Queue | SLA Target |
|---|---|---|
| Critical | P1 | Immediate acknowledgement |
| High | P2 | Expedited response |
| Medium | P3 | Standard response |
| Low | P4 | Best-effort within SLA window |

## Escalation Rules
- Any `Critical` ticket routes to primary team + on-call engineer.
- `Security/Compliance` with `High` or `Critical` severity routes directly to Security Operations.
- If regional team unavailable, reroute to global fallback queue.

## Human Override
- Agents can reassign team/priority.
- Reassignment requires reason code and is logged.

