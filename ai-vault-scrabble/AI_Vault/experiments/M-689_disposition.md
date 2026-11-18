# M689 disposition: support parity passed; runtime gate failed

**Date:** 2026-11-16  
**Primary family:** Root candidate generation and action support (streak 1 after M688 Search streak 2).  
**Classification:** Local feasibility failure; no strength claim.

The initial Tier 1 run had one test-only failure: native and Python `Move` values differed because the native adapter omits redundant `words` metadata. The legal-action assertion was corrected to compare placement keys; no algorithm or acceptance criterion changed. The original run remains in `M-689_tier1_results.json`; the correction-only retry passed **16/16** focused tests. See the amendment and retry artifacts.

The one-shot fresh local preflight collected 12 legal public decisions from source game 6890001, with four opening, four midgame, and four low-bag states. Native top-four/top-eight support passed all 24 ordered equity-value parity checks and was deterministic and legal. All selected actions were legal. No chosen actions, scores, or rewards were persisted.

The registered runtime gates did not pass: treatment p95 was **1,097.05ms** against the 1,000ms ceiling, and median paired latency ratio was **0.9763** against the required 0.70. Treatment median was 984.33ms and max 1,097.05ms; it completed a median 17 simulations versus 11.5 for control. The treatment never exceeded 1,200ms. Thus the support substitution yielded only a small latency reduction in this run while permitting more completed simulations; it did not meet the preregistered speedup claim. This is not a strength result and does not show whether the extra simulations improve decisions.

**Protocol note:** the preflight's `all_calls_within_1200ms` field also required control calls to meet 1,200ms, although the preregistered absolute call ceiling applies to treatment. One control call was 1,265.75ms. This extra control-side condition was not a preregistered gate and did not determine the disposition: the treatment p95 and paired-ratio gates independently failed. Do not rerun or reinterpret the one-shot runtime sample.

Retire the full local seed block **6890001-6890040**, including unused seeds. No Macondo seed was reserved or used. Keep M689 opt-in and unpromoted; no default, champion, ladder, or EX-182 change. Do not retune top-K sizes, widening, or clock values on these states. Implementation freeze: `M-689_implementation_freeze.json`; runtime record: `M-689_support_runtime_preflight.json`.

**Reproducibility qualification:** a post-run freeze audit found that the original freeze hashed the `scrabble_native` package initializer but omitted its loaded `.pyd` extension. The current extension hash and the limitation are recorded in `M-689_implementation_freeze_amendment01.md`; its filesystem timestamp is inconsistent with the service clock and cannot establish whether it changed before or after the run. Keep the runtime findings as observed but not fully binary-reproducible feasibility data. No rerun under M689.

## What the failure says

The native top-K path produces correct bounded supports, but this intervention did not remove enough end-to-end decision cost to satisfy the stringent 30% paired latency reduction. Since treatment completed more simulations under nearly equal total latency, generation cost is not the only material cost in the full call. The current preflight does not isolate root generation, second-node generation, rollout, or fixed overhead. Treat attribution to any one component as unverified. A future test must use a materially different mechanism and explicitly measure component costs before it claims where the time goes.

## Next route

M688 Search and M689 action support belong to distinct families; M689 resets the active substantive-family streak to one. The three-family slate `M-689_post_disposition_research_slate.md` compares Compute allocation, Evaluation/value models, and Opponent reply policy. It selects a root best-arm-identification allocator for M690 as a distinct objective from UCB regret-style allocation, with local fixed-compute decision-quality and cost validation before any external strength evaluation.
