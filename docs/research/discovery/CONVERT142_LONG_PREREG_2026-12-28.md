# CONVERT-142 long bingo spanning multiple islands: preregistration

**Tree node:** CONVERT-142 (parent A142), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-142 outcomes.

## Mechanism (frozen)

A long play uses 7 tiles, its main run length is >=9, and at least two run
tiles pre-exist on the board (through-letters). Roots are the first turn in a
fresh static-equity game with `bag>=20`, at least one legal long play, and at
least two guard-feasible top-six support plays (score >= static rank-one
support score); 60 roots `1321459001-1321471000` (first 60 valid in seed
order). Long-play enumeration is exhaustive (`native_list_plays`); misses
versus that enumeration are counted and must be zero. Initial leave-value
bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

Action universe U is eligible support plays plus all legal long plays (no
score floor on long plays, so exhaustive-generation misses are zero by
construction). For every action in U, follow four plies (root,
reply, next actor, next opponent) in 12 common public worlds under
static-equity continuation. Net long yield is actor long-play points minus
opponent long-play points over those plies (long8 plays with run length 7–8
and >=2 through-letters define the E04-filter comparator analogously).
Candidate value replaces only the leave component:
`static_equity(a) + E[net_long(a)]`. Frozen control is the guard-feasible
static-equity top. Native champion seeds `1321478001-1321478060` are compared.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1321473001-1321473120`
with `history>=2`, `bag>=20`, and at least one legal long play (cap two per
game; world seeds `1321474001 + (game_seed-1321473001)*24 + ordinal*12 + w`).
Target is net long yield over the next four plies in the actual game. The
mechanistic predictor is the mean over 12 public worlds. The persistent
comparator is the best long-play score at the snapshot (0 if none, but
snapshots require one). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1321472001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1321476001 + root_index*16 + w`. Evaluate candidate,
E04-filter comparator, static control, and native on every world: terminal
spread/MP, net long yield, and actor long points over four plies.

Gates: zero long-play misses versus exhaustive generation; candidate mean
net long yield **positive** and at least static control; transfer F **>1.0**;
retained A142 gates: candidate actor long points at least control, candidate
spread > static control and > native in mean, paired candidate-minus-native
spread bootstrap 95% CI lower >0 (seed `1321479001`, 20,000 resamples),
candidate MP not lower than control, and all 60 roots complete. Report long
yields, spreads/MP, leave bands, switches, and timing. If all gates pass add
a default-off opt-in SearchAgent option with parity/clean matched-clock
tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1321458788-1321481053`): roots `1321459001-1321471000`; selection
`1321472001-1321472720`; transfer games `1321473001-1321473120`; transfer
worlds `1321474001-1321475440`; evaluation `1321476001-1321476960`; native
`1321478001-1321478060`; bootstrap `1321479001`.
