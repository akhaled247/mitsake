# Continuation checkpoint: M823 retired; M824 fresh replication registered

## Current state

- M822 closed with its registered conservation-action agreement gate falsified (6/8 vs 6/8; CPU ratio 1.468). Its default-off implementation remains available as a reference.
- M823 cross-set fast-scan correctness fixture passed, but its fresh-cohort collector failed before recording the first pair: both arms returned and applied moves, then row construction raised `KeyError: 'value'` because SearchStats omitted the leaf value expected by the runner. No Macondo call or analyzable result exists. Retire all M823 states/seeds 8230101-8230120. Do not rerun or reuse them.
- Champion and production defaults unchanged. M796 prohibits full competitive panel on this host; M815 NWL23 cloud rights remain unresolved.

## Active registered work

M824 is registered in `experiments/M-824_cross_set_stuck_scan_fresh_replication_preregistration.md`. It adds explicit bagless leaf-value telemetry, verifies the field in preflight, preserves the M822 full-scan control and M823 cross-set treatment, and runs a fresh eight-state local cohort from seeds 8240101-8240120. The original exactness, <=0.90 geometric CPU, median-depth, and fallback gates remain unchanged. M824 is an implementation-equivalence/runtime diagnostic only.

## Exact continuation

1. Add `SearchStats.bagless_horizon_value` and assign `horizon["value"]` where the agent records bagless diagnostics.
2. Create the M824 runner from the corrected M823 collector and point it at the M824 preregistration, fresh output directory, and fresh seeds.
3. Run release build, focused native/Python tests, and preflight; verify both agent arms and value telemetry before any capture.
4. Execute M824 once and audit every source/data/result/hash artifact. Never reuse M823's state capture or outcomes.
5. Retain the fast route only as default-off. A successful cost diagnostic does not imply strength; any competitive test remains gated on M796/M815 resolution.

Reproduction for M823 stopped cohort is preserved under `external_runs/M823/`; its seeds are retired and cannot be used as a repair run.

User preference: no routine chat updates; communicate only a major milestone. No commits/pushes.
