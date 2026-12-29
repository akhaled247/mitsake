# SPACE-139 weaker-direction perpendicular route pricing: preregistration

**Tree node:** SPACE-139 (parent A139), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-139 outcomes.

## Mechanism (frozen)

Route axis: horizontal plays share a row, vertical plays share a column;
single placements use the longer run direction. Near-best routes score within
5 of the legal maximum for the rack. Dominant axis at a state is the majority
axis among near-best routes. Trigger roots are a fixed board cohort:
static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent
rack >0, near-best routes >=3 with dominant-axis share >=0.8, and at least two
guard-feasible top-six support plays (score >= static rank-one support score).
Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow the opponent reply in 12 common
public worlds and measure surviving distinct routes scoring >=25 at the
actor's next turn, split by axis relative to the root dominant axis.
Candidate value replaces only the leave component:
`static_equity(a) + 2.0 * E[surviving_perpendicular_routes(a)]`. The
total-route comparator is `static_equity(a) + 2.0 * E[surviving_total_routes(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1322850001-1322850060` are compared. Transpose parity is verified per root:
transposing board/rack inputs must swap axis counts exactly while preserving
total routes and scores.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1322835001-1322835040` with
`history>=2`, `bag>=20`, dominant-axis share >=0.8 among >=3 near-best routes
(cap three per game; world seeds
`1322837001 + (game_seed-1322835001)*36 + ordinal*12 + w`). Target is
perpendicular surviving routes at the actor's next own turn (routes whose
axis differs from the snapshot dominant axis; 0 if ended). The mechanistic
predictor is the mean over 12 public worlds. The total-route comparator is
the snapshot total surviving-route count proxy: legal plays scoring >=25 at
the snapshot (persistent count ignoring the reply block). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1322830001-1322831200` (first 60 valid in seed order);
selection worlds 12/root `1322836001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1322840001 + root_index*16 + w`. Evaluate candidate,
total-route comparator, static control, and native on every world: terminal
spread/MP, surviving perpendicular and total routes at the next turn.

Gates: candidate surviving perpendicular routes at least **10% higher** than
static control (matching total routes is not required to fall: candidate total
surviving routes not lower than control); transpose parity on every root;
transfer F **>1.0**; retained A139 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1322852001`, 20,000 resamples), candidate MP > native, and
all 60 roots complete. Report routes by axis, spreads/MP, leave bands,
switches, parity failures, and timing. If all gates pass add a default-off
opt-in SearchAgent option with parity/clean matched-clock tests; otherwise
close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1322829375-1322853305`): roots `1322830001-1322831200`; transfer games
`1322835001-1322835040`; selection `1322836001-1322836720`; transfer worlds
`1322837001-1322838440`; evaluation `1322840001-1322840960`; native
`1322850001-1322850060`; bootstrap `1322852001`.
