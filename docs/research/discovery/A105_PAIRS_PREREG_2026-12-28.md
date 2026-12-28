# A105 sparse rack-pair x remaining-supply interactions: preregistration

**Tree node:** A105 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before A105 training/holdout outcomes.

## Mechanism (frozen)

Estimate a regularized sparse table of unordered rack-letter-pair counts
interacted with public remaining tile-supply bin, fitted to terminal game
margins. At a public post-reply state, actor rack tokens (letters with `?`
bounds, at most 21 unordered pairs) increment feature index `(pair_a, pair_b,
supply_bin)`, where pair indices use the 27 letters A-Z/? (378 unordered
pairs) and `supply_bin` is public unseen total count: low `<=20`, mid
`21..45`, high `>=46` (1,134 sparse features, plus base margin+bag features).
No hidden racks, future draws, or tile identities beyond public counts are
read. Ridge regression predicts terminal actor-minus-opponent spread from
base+sparse features; frozen control is the same ridge model on the
margin+bag base features alone.

## Training and holdout prediction

- 400 fresh randomized guarded-policy games `9210000001-9210000400`
  (random guarded top-six legal support choices with logged propensities,
  static-equity below bag 20); record post-reply states history>=2, bag>=8,
  both actor perspectives, target final actor-minus-opponent spread; ridge
  alpha=10.0 fixed, no hyperparameter search; weights frozen.
- 120 fresh static-equity games `9210100001-9210100120`: post-reply states,
  equal-game held-out terminal-margin MAE candidate vs frozen control, paired
  game-cluster bootstrap 95% CI (20k resamples, seed `9210600001`). Gate:
  candidate MAE lower than frozen control with paired CI upper bound <0.

## Holdout policy screen (only if prediction gate passes)

80 fresh valid roots from `9210200001-9210200240` (static-equity prefixes
plies 3,5,7,9,11,13; bag>=20, opponent rack>0, at least two guard-feasible
support plays), native champion seeds `9210500001-9210500080`. Selection
worlds 12/root `9210300001 + root*12 + w`; evaluation worlds 16/root
`9210400001 + root*16 + w`; all six support actions evaluated under static
continuation. Candidate selects guard-feasible support action maximizing mean
ridge value over selection worlds after unknown refill/max-score reply;
compare native champion and margin+bag ridge selector. Gate: candidate mean
evaluation spread exceeds native and paired root-cluster bootstrap 95% CI
lower bound >0 for candidate-minus-native. Report deltas, regret, ranking
accuracy, switches, timing; if gate passes add default-off
`SearchAgent(a105_sparse_pairs=True)` integration with parity/clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg: train
`9210000001-9210000400`; calibration `9210100001-9210100120`; roots
`9210200001-9210200240`; selection `9210300001-9210301280`; evaluation
`9210400001-9210401280`; native `9210500001-9210500080`; bootstrap
`9210600001`.
