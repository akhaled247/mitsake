# SPACE-131 contested-square mobility swing pricing: preregistration

**Tree node:** SPACE-131 (parent A131), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-131 outcomes.

## Mechanism (frozen)

Mobility at an actor turn is the legal play count (`native_list_plays`).
A contested square is an empty cell whose best legal play using it beats the
best legal play not using it by >=10 points for the actor rack. Trigger roots
are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at least one contested square,
and at least two guard-feasible top-six support plays (score >= static
rank-one support score). Initial leave-value bands `<0`, `[0,15)`, `>=15` are
recorded descriptively.

For every guard-feasible action `a`, follow the opponent reply in 12 common
public worlds and measure actor mobility at the next own turn. Candidate
value replaces only the leave component:
`static_equity(a) + 0.05 * (E[next_mobility(a)] - root_mobility)`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1393750001-1393750060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1393730001-1393730040` with
`history>=2`, `bag>=8` (cap three per game; world seeds
`1393732001 + (game_seed-1393730001)*36 + ordinal*12 + w`). Target is actor
legal move count at the next own turn in the actual game (0 if the game ends
before). The mechanistic predictor is the mean next-turn mobility over 12
public worlds (snapshot static move + opponent reply). The raw-anchor
comparator is current mobility at the snapshot (persistent count, ignoring
the reply transition). Gates: mechanistic MAE at least **5% lower** than the
comparator and transfer F (comparator/mechanistic MSE) **>1.0**. If either
fails, close fail without policy.

## Holdout screen

60 fresh roots `1393724001-1393725200` (first 60 valid in seed order);
selection worlds 12/root `1393731001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1393740001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP and next-turn mobility
after the reply.

Retained A131 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1393760001`, 20,000 resamples), and all 60 roots complete. Report mobility
errors, spreads/MP, contested swings, leave bands, switches, and timing. If
all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1393723006-1393778753`): roots `1393724001-1393725200`; transfer games
`1393730001-1393730040`; selection `1393731001-1393731720`; transfer worlds
`1393732001-1393733440`; evaluation `1393740001-1393740960`; native
`1393750001-1393750060`; bootstrap `1393760001`.
