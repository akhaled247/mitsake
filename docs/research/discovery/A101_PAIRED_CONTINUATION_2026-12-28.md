# A101 paired continuation advantage: local development screen (gate failed, closed)

**Status:** local development screen only; default-off; no external panel,
official seeds, promotion, or strength claim. **Gate failed on paired spread
95% CI lower >0; route closed without retuning.**

## Design frozen before holdout

Checked equivalent priors first: E03 trained guard labels on one-reply rollout
differences; E01/E02 used handcrafted local board residuals; S02 used
handcrafted MLMC values; M1443 evaluated a frozen proposal on paired terminal
continuations; M1482 tested root exchanges. None trained a public-feature
action model on randomized action pairs with through-game terminal margin
labels.

- Training: 80 fresh synthetic roots (seeds `8810100001-8810100083` used;
  prefix ply mix `(3,5,7,9,11,13)`; static-equity prefix moves), 320 randomized
  top-six action pairs (4 per root), 2 common coherent public deals per root
  (world seeds `8810200001-8810200160`), 808 terminal continuations through
  game settlement with static-equity policy. Pair labels = terminal search-actor
  spread(action_i) minus spread(action_j) on the same deals.
- Features (12, actor-local public/own-rack only): score/50, KLV leave/20,
  placements/7, bingo flag, geometric exposure/10, blank kept, S kept,
  vowels/7, leave points/30, duplicates/2, main-word length/7, words/3.
- Model: linear difference ridge regression (fixed alpha=10.0, no intercept);
  frozen weights in `A101_MODEL_FREEZE_2026-12-28.json` (sha prefix
  `bd0152656b9eb8d0`). Training pair spread difference mean 3.30, SD 74.40;
  RMSE 71.78, sign accuracy 60.31%; native frozen decision mean 77.1 ms.
- Opt-in `SearchAgent(a101_paired_advantage=True)` (default off) reranks native
  top-six support by frozen linear action score, preserves original
  score-sacrifice guard, active only `bag>=20`; 6 focused tests passed and
  default-off/regression suites passed (53 tests).

## Holdout screen (independent roots/deals)

60 fresh holdout roots (seeds `8810500001-8810500061` used), 4 independent
common coherent deals per root (world seeds `8810600001-8810600240`), all six
top-six actions evaluated per root; 20,000-resample root-cluster bootstrap
seed `8810800001`. Disjoint seed bands and exact collision scan checked.

| Endpoint | Result |
|---|---:|
| Holdout N roots / deals per root | 60 / 4 |
| Regret native (mean spread) | 32.0042 |
| Regret model (mean spread) | 31.3042 |
| Regret difference model minus native | **-0.7000 (lower: PASS)** |
| Paired all-root spread delta | **+0.7000**, 95% CI **[-4.7417, +6.2667]** |
| MP delta | **+0.004167**, 95% CI [-0.0250, +0.0375] |
| Model switches vs native | **11/60 = 18.33%** (PASS >=5%) |
| Guard overrides | 25 |
| Model decision time mean / max | 0.034 ms / 0.079 ms |
| All roots completed / timing | PASS |

Gates: lower top-choice regret PASS; MP delta >=0 PASS; activation PASS;
all roots/timing PASS; **paired all-root spread 95% lower >0 FAIL**
(`-4.7417`). Route closed; no retuning, external panel, official seeds,
promotion, or default change.

Raw evidence: `A101_MODEL_FREEZE_2026-12-28.json`,
`A101_TRAINING_EVIDENCE_2026-12-28.json`, `A101_HOLDOUT_RESULTS_2026-12-28.json`;
script `docs/research/discovery/tools/a101_paired_continuation.py`;
model/default-off integration `mitsake/scrabble_engine/a101_paired_advantage_model.py`,
`agents.py`, `tests/test_a101_paired_advantage.py`.
