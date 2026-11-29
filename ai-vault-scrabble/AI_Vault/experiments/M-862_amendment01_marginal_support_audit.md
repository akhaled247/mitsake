# M862 amendment 01: pre-run marginal-support audit

**Recorded:** 2026-11-22 after source freeze v01 but before any focused test or runner execution.

## Reason

Final source review found that v01 checked treatment leaf means and bounded sampled rewards, but did not independently compare the complete paired and independent leaf-reward supports, despite the preregistration requiring identical marginals. No M862 tests or seeds had run, so this is a pre-outcome verification-coverage correction.

## Change

Add a rational support enumerator independent of the leaf sampler. Enumerate all four combinations of common/independent Rademacher world and per-leaf Rademacher noise for every leaf and shock regime; compare them to both sampler modes' formula supports and assert all support values lie in [-1,1]. Add this audit as a frozen runner gate and focused test.

No reward parameter, algorithm, budget, seed, threshold, bootstrap, or outcome gate changes. Keep all existing streams. Record revised implementation/test hashes in source freeze v02 before any test execution. If v02 fails, stop and archive; no further repair or run on those streams.
