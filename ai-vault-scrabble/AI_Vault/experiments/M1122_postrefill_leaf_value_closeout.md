# M1122 post refill leaf value closeout

**Verdict: predictive gate failed; no native integration.** This fresh local screen corrected M1121's training/inference rack mismatch: training features used the actor's complete post action rack after refill, matching native rollout leaf inference. Terminal afterstates were excluded from training rows.

The fixed 32x32 two layer model trained on 600 fresh NWL23 self play games (14,450 rows), with 120 validation games (2,902 rows) and 200 held out games (4,776 rows). Game seeds were disjoint: train 112200000-112200599, validation 112201000-112201119, held out 112202000-112202199. Smoke seed 112209999 was excluded. Data and model remained local.

| Held out metric | Model | Train baseline | Relative improvement | Paired game bootstrap 95% CI for improvement |
|---|---:|---:|---:|---:|
| Residual MAE | 52.476 | 52.528 | 0.10% | [-0.534, +0.646] |
| W/D/L log loss | 0.7231 | 0.7443 | 2.86% | [-0.0066, +0.0436] |

Both preregistered gates required at least 5% improvement and a positive paired interval. Both failed. Held out class counts were 2,365 losses, 51 draws, and 2,360 wins. Validation W/D/L log loss improved 3.50%, but residual MAE improved only 0.19%; validation did not authorize further fitting or held out tuning. The result does not establish playing strength or draw calibration.

Artifacts: `M1122_postrefill_leaf_value_preregistration.md`, `M1122_source_freeze.json`, `M1122_smoke_112209999.jsonl`, `M1122_train.jsonl`, `M1122_validation.jsonl`, `M1122_heldout.jsonl`, `M1122_leaf_model.json`, `M1122_fit_results.json`, and `M1122_heldout_results.json`. The first held out evaluator invocation stopped before writing metrics due to a NumPy generator aggregation error; the aggregation-only correction was recorded in the freeze before rerunning the same held out block. No seeds, games, source changes, or criteria were reused or revised after outcomes.

The self play console progress label still says M1121; each persisted data header and row records M1122, and all three files passed exact seed, split, game-count, post-refill rack, and terminal-row audits.

**Disposition:** stop this evaluator family. M1121's old split and this post refill split both failed to support strength integration. Keep the champion unchanged.
