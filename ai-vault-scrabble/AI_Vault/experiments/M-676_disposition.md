# M676 disposition: exact low-bag rack posterior feasibility

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 1). **Result:** exact-posterior correctness passed; registered latency feasibility failed before Macondo collection. The predictive hypothesis is unadjudicated.

## Tier 1 correctness

The standalone multiset enumerator uses physical-subset hypergeometric weights, action likelihoods, and exact refill probabilities. Ten focused tests passed, including a separate physical-tile-subset oracle, normalization, refill/rack-size invariants, invalid counts and likelihoods, zero evidence, and a fixed-seed 50,000-draw weighted-composition check. The public-transition adapter compiled, but this local feasibility run did not establish general transition parity on external trajectories.

Test command from `mitsake/`: `\.venv\Scripts\python.exe -m pytest tests/test_m676_exact_rack_belief.py -q` (10 passed). The probe runtime/source freeze v2 is `M-676_runtime_implementation_freeze_v2.json`; the initial precompile freeze is preserved and superseded by `M-676_preflight_source_correction_amendment.md`.

## Tier 2 label-blind runtime result

The one-shot probe used all 20 preregistered local NWL23 RandomAgent games (seeds 6760001–6760020), selecting the first eligible low-bag transition per seat. It made 28 exact and 28 particle calls across 19 eligible source games in 47.57 seconds. No hidden rack labels, current rack contents, or action scores were read or persisted. Integrity-independent runtime fields and source hashes are in `M-676_local_runtime_feasibility.json`.

Exact update median was **114.95ms**, p95 **1,293.54ms**. **25/28 (89.3%)** calls finished within 1,200ms, meeting that fraction gate; **27/28** finished within 2,000ms. One bag-2 state took **5,156.37ms** for 63 old-rack hypotheses, 29 posterior current racks, and 182 refill branches. This violates the preregistered hard 2,000ms maximum, so Tier 2 fails despite the median and 1,200ms rate. Particle control on this same state took 516.87ms and returned its registered `inference_budget_exhausted` fallback. The candidate cannot proceed to any Macondo rack-label cohort under this registration.

The runtime failure is localized to the frozen exact-likelihood implementation's repeated full legal-play materialization. Source audit shows the Rust `softmax_action_probabilities` path calls `generate_plays_all`, retains all scored plays, and separately accumulates their equity values for each candidate rack. The Rust source also contains a streaming softmax reducer over `generate_plays_all_streaming`; it is a plausible computational alternative, not yet parity- or latency-verified on this workload. This diagnosis does not falsify exact Bayesian support integration or establish predictive value.

## Seed and promotion disposition

Retire local feasibility seeds **6760001–6760020** after the one-shot attempt. No Macondo seed was reserved or spent; next fresh Macondo seed remains **20296238**. No posterior predictions were scored against labels. No competitive-strength, production/default/champion/EX-182, or ladder inference/change.

Do not rerun the frozen M676 implementation or reuse its local seeds. The result motivates a separately registered runtime investigation using fresh local states. The belief-state family streak remains 1 after M675 Search structure -> M676 Belief state.
