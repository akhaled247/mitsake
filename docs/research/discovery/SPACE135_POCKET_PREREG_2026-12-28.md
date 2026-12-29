# SPACE-135 sealed-pocket reopening pricing: preregistration

**Tree node:** SPACE-135 (parent A135), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-135 outcomes.

## Mechanism (frozen)

Pocket cells are empty interior squares with >=3 occupied orthogonal
neighbours (A135 enclosed holes). A bridge action places at least one tile
orthogonally adjacent to a pocket cell. Trigger roots are a fixed board
cohort: static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`,
opponent rack >0, pocket cells >=1, at least two guard-feasible top-six
support plays (score >= static rank-one support score), and eligible actions
include both a bridge and a non-bridge play. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow four plies (root, opponent reply,
next actor turn, next opponent turn) in 12 common public worlds under
static-equity continuation. Pocket points for a play are its score if any
placement lands on a root pocket cell, else 0. Net pocket points are actor
pocket points minus opponent pocket points over those four plies. Candidate
value replaces only the leave component: `static_equity(a) + E[net_pocket(a)]`.
The global-frontier comparator credits mobility gain instead:
`static_equity(a) + 0.05 * (E[next_mobility(a)] - root_mobility)`. Frozen
control is the guard-feasible static-equity top. Native champion seeds
`1324325001-1324325060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1324310001-1324310040` with
`history>=2`, `bag>=20`, pocket cells >=1 (cap three per game; world seeds
`1324312001 + (game_seed-1324310001)*36 + ordinal*12 + w`). Target is actor
pocket points at the next own turn in the actual game (0 if ended/no pocket
play). The mechanistic predictor is the mean over 12 public worlds. The
global comparator is `10 * pocket_cell_count` at the snapshot (frontier-size
only, ignoring bridge access and rival use). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1324305001-1324310999` (first 60 valid in seed order; amended
before any policy outcome was inspected: the initial 1,200-seed band yielded
only 36 valid roots, so the band was extended into the unused collision-free
gap before the selection band, which is unchanged and disjoint);
selection worlds 12/root `1324311001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1324320001 + root_index*16 + w`. Evaluate candidate,
frontier comparator, static control, and native on every world: terminal
spread/MP, net pocket points, and actor pocket points over four plies.

Gates: candidate minus static-control net pocket points at least **+1.0 over
four plies**; transfer F **>1.0**; retained A135 gates: candidate actor pocket
points at least control, candidate spread > static control and > native in
mean, paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1324328001`, 20,000 resamples), candidate MP > native, and all 60 roots
complete. Report pocket points, spreads/MP, pocket counts, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1324302884-1324329005`): roots `1324305001-1324310999`; transfer games
`1324310001-1324310040`; selection `1324311001-1324311720`; transfer worlds
`1324312001-1324313440`; evaluation `1324320001-1324320960`; native
`1324325001-1324325060`; bootstrap `1324328001`.
