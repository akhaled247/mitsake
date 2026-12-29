# SPACE-134 joint adjacent cross-check feasibility pricing: preregistration

**Tree node:** SPACE-134 (parent A134), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-134 outcomes.

## Mechanism (frozen)

A constrained cell is an empty square with at least one occupied orthogonal
neighbour. Adjacent constrained pairs are orthogonally adjacent constrained
cell pairs. A pair is independently viable when each cell is covered by some
legal play for the rack in hand; jointly viable when one legal play covers
both cells (whole-word validated by move generation). False viable pairs are
independently viable but not jointly viable (shared scarce letters make the
independent forecast wrong). Trigger roots are a fixed board cohort:
static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent
rack >0, root false viable pairs >=1, and at least two guard-feasible top-six
support plays (score >= static rank-one support score). Initial leave-value
bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow the opponent reply in 12 common
public worlds and measure joint/false viable pairs at the actor's next turn.
Candidate value replaces only the leave component:
`static_equity(a) + E[joint_next(a)] - E[false_next(a)]`. The independent
comparator values every independently viable pair:
`static_equity(a) + E[independent_next(a)]`. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1329250001-1329250060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1329230001-1329230040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1329232001 + (game_seed-1329230001)*36 + ordinal*12 + w`). Target is joint
viable pairs at the actor's next own turn in the actual game (0 if ended).
The mechanistic predictor is the mean joint count over 12 public worlds. The
independent comparator is the snapshot independent viable pair count
(ignoring joint matching). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1329227001-1329228200` (first 60 valid in seed order);
selection worlds 12/root `1329231001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1329240001 + root_index*16 + w`. Evaluate candidate,
independent comparator, static control, and native on every world: terminal
spread/MP, joint and false viable pairs at the next turn.

Gates: candidate false viable pairs at least **15% lower** than static
control with candidate joint viable pairs not lower than static control;
transfer F **>1.0**; retained A134 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1329252001`, 20,000 resamples), candidate MP > native, and
all 60 roots complete. Report pair counts, spreads/MP, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1329226290-1329253720`): roots `1329227001-1329228200`; transfer games
`1329230001-1329230040`; selection `1329231001-1329231720`; transfer worlds
`1329232001-1329233440`; evaluation `1329240001-1329240960`; native
`1329250001-1329250060`; bootstrap `1329252001`.
