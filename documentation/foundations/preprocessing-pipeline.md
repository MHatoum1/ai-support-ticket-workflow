# Preprocessing Pipeline Design

## Pipeline Steps
1. Ingest raw ticket event.
2. Normalize encoding and whitespace.
3. Strip signatures/disclaimers where safe.
4. Detect language and optionally translate to working language.
5. Redact/mask PII before model calls.
6. Split text into structured sections (issue, impact, repro, environment).
7. Emit normalized payload to enrichment services.

## Validation Rules
- Reject payloads missing `ticket_id`, `subject`, or `description`.
- Enforce UTC timestamps.
- Enforce maximum payload size and attachment metadata limits.

## Performance Targets
- Preprocessing p95 < 800ms.
- Retry transient failures with exponential backoff (max 3 attempts).

