# A110 novelty-shrunk afterstate utility: preregistration

**Tree node:** A110 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A110 outcomes.

## Mechanism (frozen)

Train linear afterstate utility Q(phi) on 300 fresh randomized guarded-policy
games `9260000001-9260000300` (public post-reply states history>=2, bag>=8,
13 public/own-rack features, target terminal actor-minus-opponent spread;
ridge alpha=10, no intercept). Standardize training features; compute each
state's Euclidean nearest-neighbor distance to the frozen training feature
matrix and scale by training median nearest-neighbor distance `d0`. At action
selection, for each post-reply simulated state use
`alpha = exp(-d/d0)` and value `alpha * Q(phi) + (1-alpha) * margin`
(native current public margin), averaged over 12 common public worlds after
candidate play/refill/max-score reply; select guard-feasible frozen top-six
action. Frozen control is Q without shrinkage (alpha=1). Rare-state stratum
is the top quartile of action novelty distance on held-out roots.

## Holdout screen

80 fresh roots from seeds `9260200001-9260200240` (first 80 valid;
static-equity prefixes plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible
support plays), native seeds `9260500001-9260500080`; selection worlds
`9260300001 + root*12 + w`; disjoint eval worlds `9260400001 + root*16 + w`.
Evaluate all six support actions under static-equity continuation to
settlement; root-cluster bootstrap 95% CI seed `9260600001`. Gate: candidate
top-choice regret (best eval support mean minus selected mean) is lower than
unshrunk Q control on rare-state roots without increasing overall mean regret
over all eligible roots (candidate overall regret <= control overall regret),
and candidate spread > native champion with paired CI lower >0. Report regret,
spread, MAE, novelty d0, switches, timing; if gates pass add default-off
`SearchAgent(a110_novelty_shrink=True)` integration with parity/clock tests;
otherwise close.

Seed bands exact-boundary checked before prereg: train
`9260000001-9260000300`; roots `9260200001-9260200240`; selection
`9260300001-9260301280`; eval `9260400001-9260401280`; native
`9260500001-9260500080`; bootstrap `9260600001`.
