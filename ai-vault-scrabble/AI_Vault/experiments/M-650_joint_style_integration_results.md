# M650 joint rack/style integration results

**Date:** 2026-11-15. **Status:** exact math and two-action integration checks passed; predictive implementation failed the registered runtime gate. **No Macondo seeds reserved or used.**

## Correctness evidence

The standalone log-space style updater passed brute-force multi-action posterior/evidence checks, zero-support and underflow cases, and exact tiny-bag hypergeometric tests. The persistent rack filter now has an opt-in style support `(1.0, 1.25)` with equal prior; each particle carries normalized style log weights, and action likelihoods update the style posterior while contributing the marginalized likelihood to rack-particle weight. Resampling preserves style weights.

The frozen two-action fixture uses fixed action likelihoods `(0.75,0.25)` followed by `(0.50,0.80)`. The resulting posterior matches `(15/23,8/23)` for each supported rack lineage, while rack weights and transition invariants remain valid. Focused persistent/style tests passed **13/13**. The shared native multi-style movegen returned the same legal counts and probabilities within 1e-12 as the old two-call implementation on the frozen opening/midgame fixtures; focused parity tests passed **2/2**. The Rust extension built successfully.

This establishes component and fixture correctness only. It does not establish full model calibration, rack-prediction improvement, or playing strength. The full Rust suite was started but interrupted when an unrelated streaming-softmax test ran beyond 60 seconds; no full-suite pass is claimed.

## Runtime gates and disposition

All three valid local runtime pilots failed the frozen 1,200ms/update gate on their first state, then stopped as preregistered:

| Variant | Fresh local seed | Valid update time | Result |
|---|---:|---:|---|
| Initial persistent style filter | 65030001 | 4.164 s | Fail; remaining 65030002-65030005 retired unopened |
| Shared legal-move generation across two styles | 65030101 | 11.913 s | Fail; remaining 65030102-65030105 retired unopened |
| Reused conditioned-refill DP table | 65030201 | 12.240 s | Fail; remaining 65030202-65030205 retired unopened |

Each valid first update returned 64/64 particles, `updated=true`, normalized rack weights, and both style components. The cost is dominated by the combined hidden-rack proposal/action-likelihood pipeline on these states; the current implementation is not feasible under the frozen budget. These one-state timings do not support a statistical comparison among variants or identify a proven bottleneck.

One additional launch accidentally reused retired seed 65030101 after the refill-DP code change (12.774 s). It is an invalid protocol deviation, retained in `M-650_invalid_reused_seed_attempt.json`, and excluded from the valid pilot table. The original detailed JSON for the first 11.913s run was overwritten; its console result and summary remain in the experiment log/report. A package-path launch failure occurred before any game state or seed access and yielded no data.

Close the M650 predictive phase as **runtime-infeasible under the preregistered 64-particle/1,200ms target**, not as a false statistical hypothesis. Do not reserve the conditional Macondo cohort, change the cap, reuse any M650 local seeds, or integrate this option into SearchAgent. Keep the opt-in exact posterior primitive and native batch API as research stepping stones; defaults remain unchanged. Next external seed remains **20271228**.

## Reproduction and artifacts

- Original finite-style preflight and freeze: `M-650_tier1_results.md`, `M-650_tier1_freeze.json`.
- Conditional model and integration rule: `M-650_persistent_rack_style_belief_preregistration.md`, `M-650_persistent_style_integration_amendment.md`.
- Shared native generation amendment/freeze/parity: `M-650_multi_style_movegen_amendment.md`, `M-650_shared_movegen_freeze.json`.
- Refill-DP reuse amendment and corrected seed freeze: `M-650_refill_dp_reuse_amendment.md`, `M-650_refill_dp_freeze_v2.json`.
- Runtime outputs: `M-650_unbatched_runtime_failure.json`, `M-650_shared_movegen_runtime.json`, `M-650_refill_dp_runtime.json`, and invalid reused-seed artifact.
- Source tests: `mitsake/tests/test_style_belief.py`, `mitsake/tests/test_observed_play_posterior.py`, `mitsake/tests/test_rust_union_candidate_parity.py`.
