# A106 future-points decomposition: preregistration

**Tree node:** A106 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A106 training/holdout outcomes.

## Mechanism (frozen)

Fit separate regularized linear models for actor future gross scoring and
rival future gross scoring from a public post-reply state, rather than one
combined net differential model that can cancel high-scoring boards.
Targets at each recorded state: `future_own = final_actor_score -
current_actor_score`; `future_rival = final_opponent_score -
current_opponent_score`. Candidate models use 13 public/own-rack features
(margin/50, sqrt_unseen/10, interaction, leave value/20, max play/50, board
tiles/100, rack composition, last scores, rack points); frozen control uses
the same separate own/rival fits on the margin+bag subset (3 features) only.
Ridge alpha=1.0 with unpenalized intercept, no hyperparameter search. Action
value = predicted future own minus predicted future rival averaged over 12
common coherent public worlds after candidate play, unknown refill, and
simulated max-score reply; selection restricted to guard-feasible frozen
top-six actions.

## Training and holdout score-error test

- 400 fresh randomized guarded-policy games `9220000001-9220000400`
  (logged propensities, static-equity below bag 20); post-reply states
  history>=2, bag>=8, both actor perspectives; future own/rival targets;
  weights frozen before holdout. Report combined-net-ceiling ablation.
- 120 fresh static-equity games `9220100001-9220100120`: per-game MAE for
  own and rival future-score predictions; paired game-cluster bootstrap 95%
  CI (20k resamples, seed `9220600001`). Gate: candidate own MAE lower than
  control own MAE AND candidate rival MAE lower than control rival MAE, each
  paired CI upper bound <0. Report combined net ablation.

## Holdout policy screen (fresh roots/worlds)

80 fresh valid roots from `9220200001-9220200240` (static-equity prefixes
plies 3,5,7,9,11,13; bag>=20, opponent rack>0, at least two guard-feasible
support plays), native champion seeds `9220500001-9220500080`; selection
worlds 12/root `9220300001 + root*12 + w`, disjoint evaluation worlds
16/root `9220400001 + root*16 + w`; all six support actions evaluated to
settlement under static continuation. Compare candidate future-difference
selector, margin+bag separated-model selector, and native champion. Gate:
candidate mean evaluation spread exceeds native and paired root-cluster
bootstrap 95% CI lower >0 for candidate-minus-native; report spread vs
margin+bag selector, regret, ranking, switches, timing. If gate passes add
default-off `SearchAgent(a106_future_points=True)` integration with parity
and clean matched clocks; otherwise close without integration.

Seed bands exact-boundary checked before prereg: train
`9220000001-9220000400`; calibration `9220100001-9220100120`; roots
`9220200001-9220200240`; selection `9220300001-9220301280`; evaluation
`9220400001-9220401280`; native `9220500001-9220500080`; bootstrap
`9220600001`.
