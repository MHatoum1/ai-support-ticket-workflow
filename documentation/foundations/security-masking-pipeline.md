# Secure Data Access and Masking Pipeline

## Access Model
- Service accounts with least privilege per subsystem.
- Role-based access controls for support, analytics, and engineering personas.
- All access events logged with actor, timestamp, and reason.

## Masking/Redaction Rules
- Mask emails, phone numbers, payment references, and physical addresses before LLM calls.
- Store both raw and masked forms only where policy permits.
- Use deterministic tokenization for reversible internal joins when needed.

## Storage and Transport
- Encrypt data in transit (TLS 1.2+) and at rest (provider-managed KMS).
- Partition logs and data by environment (`dev`, `staging`, `prod`).
- Apply retention and deletion policies consistently across storage and caches.

## Auditability
- Persist model inputs/outputs hashes, model version, and decision trace ID.
- Log human overrides and reassignment actions with reason codes.

