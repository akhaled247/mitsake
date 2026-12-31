# A109 outcome hazard chain: preregistration

**Tree node:** A109 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A109 training/holdout outcomes.

## Mechanism (frozen)

Forecast competing next-event hazards for both seats from a post-reply public
state: classes `{bingo, stall, ordinary}` where bingo = next chosen play uses
seven tiles, stall = next own legal maximum immediate score `<20`, otherwise
ordinary. Fit two separate 3-class multinomial-logistic models with the same
13 public/own-rack features: own next-event classifier and rival next-event
classifier. Frozen control is the training class-prior distribution (no
features). Action value in policy use = `p_bingo_own + p_bingo_rival -
p_stall_own - p_stall_rival`, averaged over 12 common coherent public worlds
after candidate play, unknown refill, and simulated max-score reply; select
among guard-feasible frozen top-six support actions.

## Data and holdout event log loss

- Fresh static-equity self-play games: training `9250000001-9250000400`
  (400 games), calibration `9250100001-9250100120` (120 games). Record
  post-reply states history>=2, bag>=8, both actor perspectives; labels from
  observed next mover action and next mover legal maximum score; rival label
  from following mover when present; terminal/missing labels excluded.
  Features: same 13 public/own-rack post-reply features as A102/A103. Model
  L2 `0.5*(1/N)*sum(nonbias^2)` Newton fit, frozen before holdout.
- Calibration event log loss: candidate average own+rival 3-class log loss vs
  frozen class-prior control; paired game-cluster bootstrap 95% CI (20k
  resamples, seed `9250600001`). Gate: candidate log loss lower than control
  with paired CI upper bound <0.

## Holdout policy screen

60 fresh valid roots from `9250200001-9250200240` (static-equity prefixes
plies 3,5,7,9,11,13; bag>=20, opponent rack>0, >=2 guard-feasible support
actions), native seeds `9250500001-9250500060`; selection worlds 12/root
`9250300001 + root*12 + w`, evaluation worlds 16/root
`9250400001 + root*16 + w`; candidate/control/native selected actions
evaluated under static-equity continuation. Controls: static-equity selector
(no hazard signal) and native champion. Gate: candidate mean evaluation
spread exceeds controls and paired root-cluster bootstrap 95% CI lower bound
for candidate-minus-native spread is >0. Report event log loss, spread/MP
deltas, switches, timing; if gates pass add default-off
`SearchAgent(a109_event_hazard=True)` integration with parity and clean
matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg: train
`9250000001-9250000400`; calibration `9250100001-9250100120`; roots
`9250200001-9250200240`; selection `9250300001-9250300720`; evaluation
`9250400001-9250400960`; native `9250500001-9250500060`; bootstrap
`9250600001`.
