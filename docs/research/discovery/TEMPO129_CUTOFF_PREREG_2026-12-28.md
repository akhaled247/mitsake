# TEMPO-129 exchange-cutoff option pricing: preregistration

**Tree node:** TEMPO-129 (parent A129), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-129 outcomes.

## Mechanism (frozen)

A trapped turn is an actor turn starting after the exchange cutoff
(`bag<7`, exchanges illegal) whose legal maximum play score is <15.
Roots are the first turn in a fresh static-equity game with `8<=bag<=14`,
at least two guard-feasible top-six support plays (score >= static rank-one
support score), and draw lengths straddling the cutoff
(`min_draw <= bag-7 < max_draw`); 60 roots `1314439001-1314440200` (first 60
valid in seed order).

For every guard-feasible action `a`, follow the next three own turns in 12
common public worlds under static-equity continuation and count trapped
turns. Candidate value replaces only the leave component:
`static_equity(a) - 6.0 * E[trapped_turns(a)]`. The no-option comparator
counts poor turns (`max_score<15`, any bag) instead of trapped turns in the
same trajectories: `static_equity(a) - 6.0 * E[poor_turns(a)]`. Frozen control
is the guard-feasible static-equity top. Native champion seeds
`1314460001-1314460060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1314445001-1314445040` with
`8<=bag<=14`, `history>=2` (cap three per game; world seeds
`1314447001 + (game_seed-1314445001)*36 + ordinal*12 + w`). Target is trapped
turns over the next three own turns after the snapshot in the actual game.
The mechanistic predictor is the mean over 12 public worlds. The persistent
comparator is `3.0` if the snapshot legal maximum is <15 else `0.0` (poor
rack persists, cutoff ignored). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1314446001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1314450001 + root_index*16 + w`. Evaluate candidate,
no-option comparator, static control, and native on every world: terminal
spread/MP and trapped turns over the next three own turns.

Gates: candidate trapped turns at least **10% lower** than static control;
transfer F **>1.0**; retained A129 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1314470001`, 20,000 resamples), candidate MP > native, and
all 60 roots complete. Report trapped counts, spreads/MP, poor-turn counts,
bag/draw spans at root, leave bands, switches, and timing. If all gates pass
add a default-off opt-in SearchAgent option with parity/clean matched-clock
tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1314438343-1314481672`): roots `1314439001-1314440200`; transfer games
`1314445001-1314445040`; selection `1314446001-1314446720`; transfer worlds
`1314447001-1314448440`; evaluation `1314450001-1314450960`; native
`1314460001-1314460060`; bootstrap `1314470001`.
