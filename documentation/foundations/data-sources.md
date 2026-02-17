# Data Sources Inventory

## Source Systems
| Source | Purpose | Required Data | Freshness | Owner |
|---|---|---|---|---|
| Ticketing Platform | Primary intake and lifecycle state | ticket_id, subject, description, requester, tags, timestamps, attachments | Near real-time | Support Ops |
| CRM | Customer context for severity/routing | customer_id, tier, account health, contract SLA | Hourly | RevOps |
| Incident Monitoring | Outage and service health signals | incident_id, impacted services, severity, active status | Real-time | SRE |
| On-Call Roster | Escalation target mapping | team, schedule, escalation contacts | Real-time | SRE |
| Knowledge Base | Troubleshooting context for draft generation | article_id, title, steps, product tags | Daily | Support Enablement |

## Integration Notes
- Use immutable external IDs for joins (`ticket_id`, `customer_id`, `incident_id`).
- Ingest ticket updates as events (create/update/comment/status change).
- Preserve raw payload snapshots for auditability.

