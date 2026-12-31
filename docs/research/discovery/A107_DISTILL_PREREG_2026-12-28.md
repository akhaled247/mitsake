# A107 policy-disagreement distillation: preregistration

**Tree node:** A107 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A107 training/holdout outcomes.

## Mechanism (frozen)

Distill stable action-pair rankings from two independent continuation policy
labels, abstaining on disagreement:
- P1 static-equity continuation (`static_equity_continuation` both seats to
  settlement);
- P2 reply-aware guarded depth-1 continuation (`SearchAgent(candidates=6,
  trials=1, rollout_depth=1, exact_endgame=False, candidate_pool="equity",
  reply_eval="max_score", rollout_utility="legacy",
  reject_score_sacrifice_override=True, 1000 ms cap/50 ms reserve,
  cooperative movegen)` with deterministic per-world seat seeds).
For an action pair (i,j) on 2 common coherent public worlds, each policy
gives mean terminal spread difference `D_policy = spread(i)-spread(j)`. If
both P1 and P2 have strictly positive D, label `+1` (prefer i); both strictly
negative, label `-1`; ties or sign conflicts are **abstained** and excluded
from training/accuracy. Candidate linear ranking model uses 12 A101-style
actor-public action features (score/50, KLV leave/20, placements/7, bingo
flag, geometric exposure/10, blank kept, S kept, vowels/7, leave points/30,
duplicates/2, main-word len/7, words/3); fit ridge regression `alpha=10.0` on
difference features `(phi_i - phi_j)` to signed agreements, no hyperparameter
search. Frozen control ranks actions by root static equity.

## Fresh roots and training

- Fresh static-equity prefixes: train game seeds `9230000001-9230000120`
  (use first 60 valid roots), plies cycling `(3,5,7,9,11,13)`, bag>=20,
  opponent rack>0, at least two top-six support plays. Training pair RNG is
  deterministic `random.Random(game_seed ^ 0xA107)`; sample up to 4 unordered
  support pairs per root.
- Label worlds for each pair root: `9230100001 + root_index*2 + w` (w=0,1),
  common across both actions and policies.
- Weights frozen before holdout (`a107_distill_weights.json`,
  `A107_MODEL_FREEZE_2026-12-28.json`).

## Holdout pair accuracy and policy MP

- Fresh holdout roots `9230200001-9230200120` (first 60 valid; same prefix
  rules, pair RNG `game_seed ^ 0xA107`), label worlds for pair accuracy
  `9230300001 + root_index*2 + w` (disjoint from training/eval).
- Held-out pair accuracy on agreeing-label pairs: candidate model vs frozen
  static-equity control; paired root-cluster bootstrap 95% CI (20k resamples,
  seed `9230600001`). Gate: candidate accuracy > control with paired CI lower
  bound >0.
- Holdout policy worlds: 16/root `9230400001 + root_index*16 + w`, all
  selected actions evaluated under P1 static continuation. Candidate selects
  guard-feasible support action maximizing `w·phi`; controls are frozen
  static-equity selector and native champion (`9230500001-9230500060`). Gate:
  candidate mean evaluation MP exceeds native champion and static-equity
  control, and paired root-cluster bootstrap 95% CI lower bound for
  candidate-minus-native MP is >0. Report all deltas, accuracy, switches,
  timing. If both gates pass add default-off
  `SearchAgent(a107_policy_distill=True)` integration with parity and clean
  matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg: train roots
`9230000001-9230000120`; train label worlds `9230100001-9230100240`;
holdout roots `9230200001-9230200120`; holdout label worlds
`9230300001-9230300240`; eval worlds `9230400001-9230400960`; native seeds
`9230500001-9230500060`; bootstrap `9230600001`.
