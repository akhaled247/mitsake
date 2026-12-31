# SPACE-133 two-step premium-edge expansion pricing: preregistration

**Tree node:** SPACE-133 (parent A133), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-133 outcomes.

## Mechanism (frozen)

Edge distance is the minimum over occupied cells of
`min(row, 14-row, col, 14-col)` (7 on an empty board). An outer score is a
play's score if any placement lands on row/col 0/14, else 0. Trigger roots
are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, edge distance <=3, at least
two guard-feasible top-six support plays (score >= static rank-one support
score), and at least one eligible action that lands on the edge or reduces
edge distance. Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded
descriptively.

For every guard-feasible action `a`, follow the opponent reply and the
actor's next turn in 12 common public worlds under static-equity continuation.
Net outer value is `actor_next_outer - opponent_reply_outer` (the seat
granting first profitable edge use is charged). Candidate value replaces only
the leave component: `static_equity(a) + E[net_outer(a)]`. The edge-distance
comparator uses actor outer alone: `static_equity(a) + E[actor_next_outer(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1322360001-1322360060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1322340001-1322340040` with
`history>=2`, `bag>=20`, edge distance <=3 (cap three per game; world seeds
`1322342001 + (game_seed-1322340001)*36 + ordinal*12 + w`). Target is actor
outer score at the next own turn in the actual game (0 if ended/no edge play).
The mechanistic predictor is the mean over 12 public worlds. The
edge-distance-alone comparator is `30/15/5/0` points for distance `1/2/3/>3`.
Gates: mechanistic MAE at least **5% lower** than the comparator and transfer
F (comparator/mechanistic MSE) **>1.0**. If either fails, close fail without
policy.

## Holdout screen

60 fresh roots `1322335001-1322336200` (first 60 valid in seed order);
selection worlds 12/root `1322341001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1322350001 + root_index*16 + w`. Evaluate candidate,
edge-distance comparator, static control, and native on every world: terminal
spread/MP, actor next outer, opponent reply outer, and net outer.

Retained A133 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1322362001`, 20,000 resamples), and all 60 roots complete. Report outer
scores, spreads/MP, edge distances, leave bands, switches, and timing. If all
gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1322334773-1322362780`): roots `1322335001-1322336200`; transfer games
`1322340001-1322340040`; selection `1322341001-1322341720`; transfer worlds
`1322342001-1322343440`; evaluation `1322350001-1322350960`; native
`1322360001-1322360060`; bootstrap `1322362001`.
