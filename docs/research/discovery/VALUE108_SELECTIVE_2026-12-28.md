# VALUE-108 selective-retention IPW correction: local screen (gate failed, closed)

**Tree node:** VALUE-108 (parent A108); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Primary
policy-value bias and transfer gates failed; policy stage not run; route
closed.**

240 fresh selective randomized historical-roots rows
`1300000001-1300000600` (rank-weighted guarded propensities favoring
higher immediate score; mean propensity 0.3913, min 0.05, max 0.5556; ESS
180.26 = 0.751 of roots) and 240 separate uniform intervention rows
`1300100001-1300100600`. Candidate = four-fold cross-fitted 12-feature ridge
`Q_oof` plus logged `1/p` residual ridge; control = regression alone on the
uniform intervention block. Holdout 80 fresh roots
`1300200001-1300200240`, 16 common public evaluation worlds/root
`1300400001-1300401280`.

- Absolute policy-value bias candidate **58.6559** vs uniform-block control
  **52.3220** (reduction **-12.11%**; gate >=20%; FAIL).
- Transfer F (control/candidate selected-action squared error) **0.8520**
  (gate >1.0; FAIL).
- Effective sample size **0.7511** of selective roots (gate >=0.40; PASS).
- All 80 holdout roots complete; no policy spread/native stage, integration,
  parity/clock claim, or default change.

Evidence: `VALUE108_SELECTIVE_PREREG_2026-12-28.md`,
`VALUE108_MODEL_FREEZE_2026-12-28.json`,
`VALUE108_TRAINING_EVIDENCE_2026-12-28.json`,
`VALUE108_SELECTIVE_WEIGHTS_2026-12-28.json`,
`VALUE108_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/value108_selective.py`.
