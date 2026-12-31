# Prefix-only correction of M1487/M1488 pre-move value evidence (2026-12-27)

**Stage:** exploration only. Public archived-cohort retrospective analysis;
no training, integration, official seeds, external games, defaults, new panel,
or strength claim. The old EXPL-1487/EXPL-1488 artifacts are preserved
unchanged; this note and
`ai-vault-scrabble/AI_Vault/experiments/PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.json`
supersede their pre-move decision-state claims.

## Timing leak independently confirmed

In `m1487_m1373_decision_state_probe.py` and
`m1488_m1373_cross_cohort_probe.py`, the owner map is updated from
`board_before -> board_after` **before** emitting the pre-move Search row. As a
result, squares added by the current chosen move are marked in `owner` while
still empty on the feature board. The model input therefore discloses future
placement squares.

Independent reconstruction reproduces the old metrics exactly and counts:

- Legacy leaky rows with an owner marker on at least one empty square:
  **5,279 / 5,331 Search rows (99.0%)**; marker cells: M1474 5,815, M1475
  5,710, M1476 9,571.
- Prefix-only rows with an owner marker on an empty square: **0 / 5,331**.
- Prefix-only occupied-square owner checks: **262,322 occupied cells checked,
  0 missing/mismatched owners**; **937,153 empty cells checked, 0 non-zero
  owners**; 0 board-continuity errors and 0 owner-update errors.
- Old artifact metrics reproduced within 1e-7 (logloss), exact accuracy, exact
  Brier for all three cohorts.

Corrected construction applies each row's `board_before -> board_after` update
only after emitting that decision's row. Feature inputs use only the current
prefix board, current public rack, current scores, current bag count, turn
index, and the prefix-only owner map. The old scripts also hardcoded the
`kind=play` placeholder `(1,0,0)` in globals for every row; the corrected
script keeps that constant (no future action information), noting that 52/5331
Search rows were actually pass/exchange (M1474 14 pass; M1475 16 pass + 1
exchange; M1476 21 pass). This is a limitation, not a leak.

## Same frozen model, prefix-only inputs, three released cohorts

Frozen model: `M1373_models/candidate.pt` (hash matches `fit.json`). No-fit
public baseline: final spread ~ Normal(mean=acting margin,
sd=`25*sqrt(1+bag/8)`), draw for final spread in `[-0.5,+0.5]`, loss below and
win above; three-class summed Brier and clipped logloss. Independently computed
baseline Brier values match the stated reference:
**0.2927225 / 0.2969365 / 0.3499933** (reference 0.2927 / 0.2969 / 0.3500).

| Cohort | Rows / games | Old leaky Brier | Corrected model Brier / logloss / acc | Baseline Brier / logloss / acc | Delta Brier model-baseline [95% seed-cluster CI] | Delta logloss [95% CI] |
|---|---:|---:|---|---|---|---|
| M1474 | 1461 / 120 | 0.3233 | 0.3219 / 0.4981 / 0.7598 | 0.2927 / 0.4482 / 0.7817 | +0.0292 [+0.0031, +0.0558] | +0.0499 [+0.0051, +0.0968] |
| M1475 | 1458 / 120 | 0.3212 | 0.3204 / 0.5021 / 0.7545 | 0.2969 / 0.4859 / 0.7860 | +0.0235 [-0.0090, +0.0552] | +0.0162 [-0.0343, +0.0638] |
| M1476 | 2412 / 200 | 0.3816 | 0.3788 / 0.5885 / 0.7094 | 0.3500 / 0.5582 / 0.7318 | +0.0288 [+0.0031, +0.0543] | +0.0302 [-0.0116, +0.0720] |
| Combined | 5331 / 440 | — | 0.3472 / 0.5401 / 0.7355 | 0.3198 / 0.5083 / 0.7603 | +0.0274 [+0.0114, +0.0438] | +0.0318 [+0.0051, +0.0584] |

Positive delta means the model is worse than baseline. Uncertainty is a
20,000-replicate percentile bootstrap clustered by game seed/deal (60/60/100
clusters per cohort; 220 combined).

Corrected model Brier is slightly better than the leaky evaluation (e.g.
M1474 0.3219 vs 0.3233) because the empty-square owner markers were
out-of-distribution for the model, but the model still loses to the much
simpler score+bag baseline on every cohort. The old pre-move claims are
superseded because their inputs were not public pre-move states regardless of
the sign of that metric change.

## Phase/detail check, especially bag 1-6

Combined phase metrics (same prefix-only rows):

| Phase (bag before) | Rows | Model Brier / logloss / acc | Baseline Brier / logloss / acc | Delta Brier [95% CI] |
|---|---:|---|---|---|
| 0 | 650 | 0.1471 / 0.2678 / 0.9062 | 0.1117 / 0.2287 / 0.9292 | +0.0353 [+0.0134, +0.0581] |
| 1-6 | 427 | 0.2342 / 0.4058 / 0.8384 | 0.2215 / 0.4701 / 0.8525 | +0.0128 [-0.0189, +0.0434] |
| 7-14 | 456 | 0.2727 / 0.4840 / 0.8180 | 0.2395 / 0.4315 / 0.8355 | +0.0331 [+0.0082, +0.0587] |
| 15-30 | 843 | 0.3297 / 0.5373 / 0.7711 | 0.2934 / 0.4798 / 0.8055 | +0.0363 [+0.0111, +0.0618] |
| 31+ | 2955 | 0.4241 / 0.6288 / 0.6602 | 0.3997 / 0.5953 / 0.6853 | +0.0244 [+0.0077, +0.0415] |

At bag 1-6 the model's point estimates are slightly worse on Brier
(+0.0128, CI crosses zero) and accuracy (0.8384 vs 0.8525), while clipped
logloss is lower by -0.0643 with CI **[-0.1483, +0.0095]** (also crosses zero).
No phase shows a reliable Brier gain over the no-fit score+bag baseline; the
apparent bag 1-6 logloss edge is not supported by Brier/accuracy or CI
exclusion. Per-cohort phase results are in the JSON; bag 0 model Brier is
worse than baseline in all three cohorts, reversing the old leaky claim of
strong late-game calibration.

## Separate interpretation of M1486 and DEV-1489

- **M1486** is a post-action / next-search-rack validation, not a pre-move
  evaluation. It remains separately interpreted and cannot be cited as
  pre-move public-decision evidence; its model inputs include the next Search
  rack after opponent/draw progression.
- **DEV-1489** applies actions and an opponent reply with owner tracking and
  evaluates a leaf state; its negative paired proxy result is a separate
  mechanism test, not rescued or invalidated by this pre-move timing
  correction. No leaf action result follows from the corrected pre-move table.

## What would justify action-level work

None follows from this evidence. Before any action-level or training work, a
materially different representation/model would need to beat the score+bag
baseline on proper probabilistic scores with seed-cluster CIs excluding zero
in a relevant regime (especially bag 1-6 or near-boundary states), and then
survive a prespecified fresh-cohort replication plus an action-choice proxy.
The current frozen model is robustly worse than baseline overall and shows no
reliable beyond-score/phase signal.

## Sources and reproduction

- Script: `mitsake/scripts/prefix_only_value_leak_probe.py`
- Artifact:
  `ai-vault-scrabble/AI_Vault/experiments/PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.json`
- Preserved old artifacts: `EXPL1487_decision_state_probe.json`,
  `EXPL1488_cross_cohort_probe.json`, `M1486_zero_shot_validation.json`
- Model/feature code: `training/m1373_spatial_outcome.py`,
  `training/m1243_spatial_value.py`, `training/m1373_evaluate.py`
- Old scripts superseded for pre-move claims:
  `mitsake/scripts/m1487_m1373_decision_state_probe.py`,
  `mitsake/scripts/m1488_m1373_cross_cohort_probe.py`
