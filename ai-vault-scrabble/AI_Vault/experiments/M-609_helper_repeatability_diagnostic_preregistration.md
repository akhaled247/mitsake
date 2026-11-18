# M609 preregistration: Macondo helper inference repeatability

**Date:** 2026-11-14. **Class:** development-only protocol diagnostic; no predictive or strength inference.

## Motivation

M608's label-blind Phase A and label-scoring Phase B used the same pinned helper, seed, fixtures, and nominal settings but failed exact telemetry parity. History parity, inferred-rack count, simulation count, posterior count, and completeness matched all 19 rows; move parity was 14/19 and search-details parity 8/19. Before designing another rack-prediction confirmation, determine whether the discrepancy comes from deadline-limited move search, stochastic inference, or the diagnostic label hook.

## Frozen procedure

- Use only the first two M608 clean development fixtures by ascending seed: 20270433 and 20270434. Their target labels are already open; this test makes no predictive claim and will not estimate strength.
- Pin the same isolated Macondo v0.13.9 context-bound helper, NWL23 data/runtime, one thread, helper seed, two mini-simulations, 200 iterations, tau 0.05, and 3-second decision context as M608.
- For each fixture, execute three calls without `MACONDO_BOT_TRUE_LEAVE`, then three calls with the fixture's known leave supplied to the diagnostic scorer. Use the same environment and call order for each fixture; per-call cap 8 seconds.
- Compare history parity, return/timeout, inference diagnostics, inferred-rack count, move, search details, and (labelled calls only) true-leave score. Do not filter calls or replace fixtures.
- Primary diagnostic: repeatability counts by field and whether enabling the post-search scoring hook changes any inference diagnostics. Record wall/inference times and all raw stdout/stderr.
- Falsification: any mismatch across the three calls for inference diagnostics or true-leave score disproves exact seeded repeatability at this setting. Search move/details variance alone indicates the full decision is deadline-sensitive but does not establish inference variance.

## Interpretation limits

This is a diagnostic on opened development fixtures only. It does not estimate predictive lift, validate budget 2, justify tuning, or change defaults/champion. M608's invalid confirmation remains closed. A future predictive confirmation must use an estimator and scoring design compatible with the repeatability actually observed.

