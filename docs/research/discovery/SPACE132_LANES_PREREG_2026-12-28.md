# SPACE-132 surviving 25-point route packing pricing: preregistration

**Tree node:** SPACE-132 (parent A132), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-132 outcomes.

## Mechanism (frozen)

A route is a legal play scoring >=25 (`native_list_plays`); its footprint is
its placement cells. Packed routes are selected greedily by descending score
subject to disjoint footprints. Surviving routes after a single feasible block
use the worst single footprint cell removal (repack greedily; best remaining
packed count). Trigger roots are a fixed board cohort: static-equity prefixes
plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, root routes >=2
with packed count >=2, and at least two guard-feasible top-six support plays
(score >= static rank-one support score). Initial pack count is fixed within
each root across actions. Initial leave-value bands `<0`, `[0,15)`, `>=15` are
recorded descriptively.

For every guard-feasible action `a`, follow the opponent reply in 12 common
public worlds and measure surviving packed routes at the actor's next turn.
Candidate value replaces only the leave component:
`static_equity(a) + 10 * E[surviving_routes_after_block(a)]`. The total-count
comparator prices raw route count instead:
`static_equity(a) + 10 * E[raw_route_count_next(a)]`. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1324590001-1324590060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1324570001-1324570040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1324572001 + (game_seed-1324570001)*36 + ordinal*12 + w`). Target is packed
route count at the actor's next own turn in the actual game (0 if ended). The
mechanistic predictor is the mean over 12 public worlds. The raw-count
comparator is the current 25-point route count at the snapshot (persistent
count ignoring the reply/block transition). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1324565001-1324566200` (first 60 valid in seed order);
selection worlds 12/root `1324571001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1324580001 + root_index*16 + w`. Evaluate candidate,
total-count comparator, static control, and native on every world: terminal
spread/MP, surviving packed routes, and raw route counts at the next turn.

Gates: candidate surviving packed routes at least **10% higher** than static
control at fixed initial pack count (same roots); transfer F **>1.0**;
retained A132 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1324592001`, 20,000 resamples), candidate MP > native, and all 60 roots
complete. Report routes/packs, spreads/MP, leave bands, switches, and timing.
If all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1324563884-1324593975`): roots `1324565001-1324566200`; transfer games
`1324570001-1324570040`; selection `1324571001-1324571720`; transfer worlds
`1324572001-1324573440`; evaluation `1324580001-1324580960`; native
`1324590001-1324590060`; bootstrap `1324592001`.
