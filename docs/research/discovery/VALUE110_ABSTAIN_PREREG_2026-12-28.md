# VALUE-110 training-support abstention and calibration shrinkage: preregistration

**Tree node:** VALUE-110 (parent A110), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before VALUE-110 training/calibration/holdout outcomes.

## Mechanism (frozen)

Afterstate utility `Q(phi)` = linear ridge on the 13 public/own-rack
`post_reply_features` (`history>=2`, `bag>=8`), target terminal actor-minus-
opponent spread, ridge alpha=10, no intercept, trained on 300 fresh randomized
guarded-policy games. Training choices at `bag>=20` are uniform over
guard-feasible frozen top-six support plays with logged propensities; below
`bag>=20` or when fewer than two guarded plays static-equity continuation.
Neighbor distance is Euclidean on features standardized by training mean/std;
`d0` is median training nearest-neighbor distance. Legacy continuation value
after the simulated reply is `margin = actor score - opponent score`.

On separate fresh static calibration deals, fit piecewise least-squares
shrinkage `alpha(d) = clip(Cov(Q-margin, y-margin)/Var(Q-margin), 0, 1)` in
five equal-count novelty-distance bins (calibration states with `d <= p95`);
above calibration p95 distance the learned value is outside training support
and abstains to legacy (`alpha=0`). Candidate afterstate value =
`margin + alpha(d) * (Q - margin)`. Frozen control without the distance signal
is global constant shrinkage `margin + alpha0 * (Q - margin)` with `alpha0`
fit on all calibration states. For policy comparison at equal switch rate, a
constant-shrinkage grid `{0.00,0.05,...,1.00}` is matched after selection-world
decisions to the candidate root-level switch rate (switch versus frozen
static-equity top; ties closest to `alpha0`); evaluation outcomes are not
consulted for matching. Unshrunk `Q` and static-equity top are also reported.

## Data bands (exact-boundary collision-checked)

Train randomized guarded games `1336576001-1336576300`; calibration static
games `1336577001-1336577120`; transfer static games
`1336578001-1336578080`; holdout roots `1336580001-1336580800` (first 80 valid
trigger roots: static-equity prefixes plies `(3,5,7,9,11,13)` cycling over
valid root indices, `bag>=20`, opponent rack>0, at least two guard-feasible
top-six support plays). Selection worlds 12/root
`1336590001 + root_index*12 + w`; evaluation worlds 16/root
`1336600001 + root_index*16 + w`; native champion seeds
`1336610001-1336610080`; bootstrap seed `1336615001` (20,000 resamples). All
inside the collision-free gap `1336575758-1336623127`.

## Holdout screen

Action support is the frozen top-six play support; guarded eligible actions are
those with score >= top support score. Action values average 12 common coherent
public worlds: apply action, apply deterministic max-score opponent reply, then
use post-reply candidate/control afterstate values; terminal spreads are used
directly. Root novelty is the mean training-neighbor distance over simulated
post-reply states for eligible actions, computed before evaluation outcomes.
The most distant training-defined decile is roots at or above the 90th
percentile of root novelty. Regret is best evaluation support mean minus
selected action evaluation mean (16 disjoint worlds, static-equity terminal
continuation). Transfer F is calibration-independent prediction MSE ratio
(global constant shrinkage / candidate) on the transfer states.

Gates: rare-decile candidate regret at least **10% lower** than global
constant-shrinkage control at equal switch rate (and paired bootstrap 95% CI
upper <0); transfer F **>1.0**; retained A110 gates: rare candidate regret
lower than matched control, overall candidate mean regret <= matched control
mean regret, candidate eval spread > native champion with paired candidate-
minus-native 95% CI lower >0, and all 80 roots complete. Report P(global
matched alpha), candidate switch rate, both control spreads/regrets/MP,
novelty distribution/d0, calibration alphas, transfer MSE/MAE, timing, and
selection parity. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.
