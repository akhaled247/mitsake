# TEMPO-123 premium first-use survival pricing: preregistration

**Tree node:** TEMPO-123 (parent A123), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-123 outcomes.

## Mechanism (frozen)

Multiplier tier points for a play sum frozen weights over placements landing
on premium squares: DL=1, TL=3, DW=2, TW=4. Exposed premiums are uncovered
premium squares adjacent to a covered square (center counts exposed before
any move). Trigger roots are a fixed board cohort: static-equity prefixes
plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at least three
exposed premium squares, at least two guard-feasible top-six support plays
(score >= static rank-one support score), and eligible immediate multiplier
points spanning >=2. Initial leave-value bands `<0`, `[0,15)`, `>=15` are
recorded descriptively.

For every guard-feasible support action `a`, follow four plies (root action,
opponent reply, next actor turn, next opponent turn) in 12 common public
worlds under static-equity continuation. Discounted net multiplier points
weight plies `[1.0, 0.9, 0.7, 0.6]` (first-use survival depreciation; actor
captures positive, opponent captures negative). Candidate value replaces only
the leave component: `static_equity(a) + E[discounted_net_multiplier(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1374380001-1374380060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1374365001-1374365040` with
`history>=2`, `bag>=8` (cap three per game; world seeds
`1374366001 + (game_seed-1374365001)*36 + ordinal*12 + w`). Target is
undiscounted net multiplier points over the next four plies from the snapshot
turn in the actual game (fewer if the game ends). The mechanistic predictor
is the mean undiscounted net over 12 public worlds. The persistent-inventory
comparator is the maximum immediate multiplier points among the snapshot
actor's top-six support plays (no survival/reply transition). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1374354001-1374355200` (first 60 valid in seed order);
selection worlds 12/root `1374360001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1374370001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP, undiscounted net and
actor multiplier points over four plies.

Gates: candidate minus static-control undiscounted net multiplier points at
least **+1.0 over four plies**; transfer F **>1.0**; retained A123 gates:
candidate actor multiplier points over four plies at least control, candidate
MP > native in mean with paired candidate-minus-native MP bootstrap 95% CI
lower >0 (seed `1374390001`, 20,000 resamples), and all 60 roots complete.
Report nets/components, spreads/MP, exposed counts, leave bands, switches,
and timing. If all gates pass add a default-off opt-in SearchAgent option
with parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1374352686-1374393714`): roots `1374354001-1374355200`; selection
`1374360001-1374360720`; transfer games `1374365001-1374365040`; transfer
worlds `1374366001-1374367440`; evaluation `1374370001-1374370960`; native
`1374380001-1374380060`; bootstrap `1374390001`.
