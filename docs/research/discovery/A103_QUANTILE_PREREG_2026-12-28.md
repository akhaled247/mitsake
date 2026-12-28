# A103 conditional quantile score forecast: preregistration

**Tree node:** A103 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A103 training/holdout outcomes.

## Mechanism (frozen)

Fit linear conditional quantiles of terminal public actor-minus-opponent
score differential from post-reply public state features at quantile levels
`{0.10,0.25,0.50,0.75,0.90}`. Value a candidate play by averaging over the
five predicted quantiles of the linking score `sigmoid(q / 10.0)` (a monotone
win+tie proxy integrating asymmetric downside/upside), over 12 common coherent
public worlds after candidate play, unknown refill, and simulated max-score
reply. Selection restricted to guard-feasible frozen top-six support actions;
original score floor and support fixed. Default-off design
`SearchAgent(a103_quantile_forecast=True)` if policy gate passes.

- Training: 400 fresh randomized guarded-policy games
  `9180000001-9180000400`; same randomized guarded top-six protocol as A102
  (logged propensities), static-equity below bag 20; record post-reply states
  with history>=2, bag>=8, both actor perspectives; target = final actor score
  minus final opponent score.
- Candidate features: same 13 public/own-rack features as A102
  (`margin/50`, `sqrt_unseen/10`, interaction, leave value/20, max play/50,
  board tiles/100, rack composition, last scores, rack points).
- Frozen control baseline: same quantile regression on margin+bag features
  only (`margin/50`, `sqrt_unseen/10`, `margin_sqrt/100`). Quantile fits by
  pinball-loss Adam optimization (fixed step 0.05, 1200 iterations, fixed
  quantile levels, no hyperparameter search); weights frozen before holdout.

## Holdout calibration (fresh games/states)

120 fresh static-equity games `9180100001-9180100120`, post-reply states with
history>=2, bag>=8, both perspectives. Evaluate quantile CRPS proxy: mean
2*pinball loss over frozen quantile levels per state, equal-weight per game
cluster. Gate: candidate CRPS proxy lower than margin+bag control with paired
game-cluster bootstrap 95% CI for candidate-minus-baseline upper bound <0
(20,000 resamples, seed `9180600001`). Report per-quantile pinball loss.

## Holdout policy screen (fresh roots/worlds)

80 fresh roots (`9180200001-9180200160`, first 80 valid; static-equity prefix
plies 3,5,7,9,11,13; bag>=20, opponent rack>0, at least two guard-feasible
support plays), native champion seeds `9180500001-9180500080`.
Selection worlds 12/root `9180300001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `9180400001 + root_index*16 + w`; all six support actions
evaluated to settlement under frozen static-equity continuation. Compare
candidate quantile selection vs margin+bag quantile baseline, mean post-reply
margin ablation, and native champion. Gate: candidate eval MP exceeds
baseline and native in mean and paired root-cluster bootstrap 95% CI for
candidate minus baseline MP has lower bound >0. Report brier/pinball, deltas,
regret, ranking accuracy, switches, guard overrides, timing and parity/clock
checks if integration is reached. No external panel/default change/official
seeds/strength claim.

Seed bands exact-boundary checked before prereg:
train `9180000001-9180000400`; calibration `9180100001-9180100120`; roots
`9180200001-9180200160`; selection worlds `9180300001-9180300960`;
evaluation worlds `9180400001-9180401280`; native seeds
`9180500001-9180500080`; bootstrap `9180600001`.
