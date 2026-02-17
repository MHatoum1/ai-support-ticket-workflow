# Phased Rollout Plan

## Stages
- `pilot`: low-risk subset of traffic
- `limited`: broader customer subset
- `full`: all production traffic

## Promotion Rules
- KPI improvement is confirmed.
- Sev-1 regressions are zero.
- Shadow-mode divergence is within approved threshold.

## Operational Notes
- Each promotion requires explicit approval and monitoring window.
- Record stage transitions and rationale in change logs.
