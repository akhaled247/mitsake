# M861 amendment 01: exact rational channel check and smoke-seed retirement

**Recorded:** 2026-11-22, after frozen v01 focused tests failed and before any runner trajectory was evaluated.

## Preserved first outcome

Freeze v01 hashes are in `M-861_pomcp_source_freeze_v01.md`. The focused suite returned 3 passed / 1 failed in 1.460 seconds. The failing case compared binary float `1.0/3.0` converted to a decimal `Fraction` with exact rational `1/3`; the two differ by representation (`3333333333333333/10^16` versus `1/3`) despite the treatment channel being the intended normalized approximation. The oracle and runner did not execute. Preserve the captured output under `children/M-861/tier1_test_stdout.txt`; no algorithm-strength inference is permitted.

## Pre-run repair and seed accounting

1. Change the channel comparison to an explicit absolute tolerance of `1e-15`; do not alter any probabilities, values, gates, or utility.
2. Move test-only smoke seeds to `8619001` and `8619002` so focused tests cannot consume a registered runner stream.
3. Retire runner label `8610001`, which the failed test run already used for 1,000- and 2,000-trajectory key checks. The runner had not started. Replace the entire paired runner block with fresh labels `8611001` through `8611016`; they are reserved only for this one amended run.
4. Keep the original 20,000 trajectories, three channel scenarios, 14/16 action gates, exact oracle, treatment, comparator, and 30-second cap unchanged. No output-based tuning or threshold change.

Implement these repairs only after this amendment is recorded. Create source freeze v02 with all revised hashes before running any further test or runner. If the corrected focused suite fails, stop without running the oracle/runner and preserve that failure; do not try a third implementation on the same v02 stream block.
