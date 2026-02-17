# Shadow Mode Runbook

## Objective
Run candidate workflow logic on mirrored ticket traffic without affecting production decisions.

## Steps
1. Keep production workflow as source-of-truth output.
2. Run candidate workflow on same incoming ticket payloads.
3. Compare key outputs: category, severity, assigned team, priority queue, missing fields.
4. Track divergence rates and review `recommended_action` from shadow comparison.
5. Promote to next rollout stage only when divergence is within accepted limits.

## Exit Criteria
- No Sev-1 regressions in shadow period.
- Divergence trend stable and reviewed.
- Stakeholder sign-off for promotion.
