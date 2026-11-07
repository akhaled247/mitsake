# M-302 — Offline pairwise teacher-action ranker results

**Disposition:** validation gate failed; do not port or open the replacement test  
**Date:** 2026-11-05  
**Rung:** 13 remains blocked; offline imitation metrics are not strength evidence.

## Frozen protocol

Fit the preregistered linear pairwise-logistic ranker on M-299 pilot plus M-300 training groups (24 complete seed groups, 282 decision rows). Select the checkpoint only on M-300 validation (8 complete seed groups, 101 rows; 96 in-pool teacher choices and 1,598 chosen-vs-unchosen comparisons). Out-of-pool teacher choices were excluded. M-300's original test split was retired, and the M-301 replacement test data were not opened.

The deterministic full-batch fit used 200 epochs, learning rate `0.1`, L2 `0.01`, training-only feature normalization, and validation pairwise log loss for checkpoint selection. The selected checkpoint was epoch 200.

## Validation result

| Metric (decision-macro) | Static-equity baseline | Pairwise ranker | Difference |
|---|---:|---:|---:|
| Pairwise accuracy | 0.95848 | 0.94730 | -0.01118 |
| Mean reciprocal rank | 0.86402 | 0.77257 | -0.09145 |
| Teacher-choice top-1 agreement | 0.80208 | 0.64583 | -0.15625 |
| Pairwise logistic loss | 0.31938 | 0.18542 | -0.13395 |

The preregistered pass gate required pairwise accuracy at least **0.03** above static equity and no worse reciprocal rank. Pairwise accuracy instead fell by 1.12 percentage points, and reciprocal rank also fell. The lower logistic loss reflects better probability scaling but does not meet the ranking objective. Mark the learned-ranker utility as **not demonstrated** and do not tune features, optimizer, or model class against these validation groups.

Per-seed metrics are in the validation artifact. They are model-selection diagnostics only; there is no confidence interval, match result, or rung inference.

## Reproducibility and artifacts

- [Preregistration](M-302_pairwise_ranker_preregistration.md)
- [Validation metrics](M-302_pairwise_ranker_validation.json)
- [Frozen exploratory model artifact](M-302_pairwise_ranker_model.json) — retained for provenance, not shipped or integrated
- Training and validation source hashes are embedded in both JSON artifacts; replacement-test status is `not opened`.
- Implementation and focused correctness tests: `mitsake/scripts/m302_pairwise_ranker.py`, `mitsake/tests/test_m302_pairwise_ranker.py`.

Focused tests passed: **4 passed**. No Rust or engine search code changed; no release build or strength panel applies to this offline-only experiment.

## Decision

Stop this ranker path under the preregistered rule. Keep M-301 test rows sealed. Survey a different mechanism for the next strength hypothesis; any future strength trial must use fresh registered seeds, the approved post-EX-239 exploration allowance, matched treatment/control compute, and replay, while formal promotion remains on EX-182.
