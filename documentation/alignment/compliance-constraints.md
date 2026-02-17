# Compliance Constraints (Draft)

## Data Classification
- Treat customer identifiers, emails, phone numbers, addresses, and payment references as sensitive.
- Classify free-text ticket bodies as potentially containing PII.

## Required Controls
- PII masking/redaction before model prompts where possible.
- Least-privilege access to ticket content and enriched outputs.
- Encryption in transit and at rest for ticket data stores.
- Immutable audit logs for model decisions and human overrides.

## Retention and Deletion
- Store processing logs according to retention policy (proposed: 12 months unless stricter policy applies).
- Support deletion and export requests for data subject rights.
- Ensure downstream caches respect deletion requests.

## Compliance Baselines
- SOC 2: access control, change management, logging, incident response evidence.
- GDPR: lawful basis, minimization, retention limits, DSAR support, cross-border handling.

## Operational Requirements
- Maintain model version traceability per ticket.
- Document prompt and model changes with approval records.
- Run quarterly access review for systems handling support data.

