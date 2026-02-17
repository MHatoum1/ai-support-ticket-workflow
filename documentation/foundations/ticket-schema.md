# Normalized Ticket Schema (v1)

## Core Entity
| Field | Type | Required | Description |
|---|---|---|---|
| ticket_id | string | Yes | Unique ticket identifier |
| created_at | datetime | Yes | Ticket creation timestamp (UTC) |
| updated_at | datetime | Yes | Last update timestamp (UTC) |
| customer_id | string | No | Customer/account identifier |
| customer_tier | enum | No | `Enterprise` / `Business` / `Standard` |
| region | enum | No | `NA` / `EMEA` / `APAC` |
| subject | string | Yes | Ticket title |
| description | string | Yes | Ticket body text |
| attachments | array<object> | No | Attachment metadata |

## Enriched Fields
| Field | Type | Description |
|---|---|---|
| category | enum | Predicted category label |
| category_confidence | float | 0.0 to 1.0 |
| severity | enum | `Low` / `Medium` / `High` / `Critical` |
| severity_confidence | float | 0.0 to 1.0 |
| severity_rationale | string | Explanation for severity |
| extracted_fields | object | Parsed structured fields |
| missing_fields | array<string> | Required fields not found |
| duplicate_candidates | array<object> | Candidate ticket IDs and scores |
| response_draft | string | Editable response text |
| assigned_team | string | Routing outcome |
| priority_queue | string | `P1` / `P2` / `P3` / `P4` |
| escalation_required | boolean | Escalation decision |

## Audit Fields
| Field | Type | Description |
|---|---|---|
| model_version | string | Model/prompt version used |
| decision_trace_id | string | Correlation ID across services |
| human_override | boolean | Whether agent changed AI output |
| override_reason | string | Reason code for changes |

