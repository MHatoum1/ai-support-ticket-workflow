# Retention and Deletion Workflows

## Purpose
Define operational workflows for data retention and deletion to support auditability and compliance.

## Retention Workflow
- Decision audit records and correction logs are retained for a policy-defined window (default implementation supports configurable days).
- A scheduled retention job calls `ObservabilityService.apply_retention_policy(retain_days=...)`.
- Records older than the cutoff are removed and the job reports counts for removed decision/correction records.
- Retention job output must be stored in operational run logs.

## Ticket-Scoped Deletion Workflow
- For data subject requests or internal compliance actions, call `ObservabilityService.delete_ticket_data(ticket_id=...)`.
- The deletion result includes counts of removed decision/correction records for traceability.
- Downstream systems should execute corresponding deletion hooks for mirrored stores/caches.

## Governance Controls
- Retention and deletion operations are restricted to approved operators/services.
- Every retention/deletion execution should be accompanied by change ticket or runbook reference.
- Quarterly review should validate policy windows and deletion effectiveness.
