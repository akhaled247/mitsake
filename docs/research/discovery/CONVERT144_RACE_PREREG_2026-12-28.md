# CONVERT-144 first-bingo race pricing: preregistration

**Tree node:** CONVERT-144 (parent A144), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-144 outcomes.

## Mechanism (frozen)

First-bingo race over four plies (actor, rival, actor, rival) under
static-equity continuation has three outcomes: actor first, rival first, or
neither (including game end with no bingo). Trigger roots are a fixed board
cohort: static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`,
opponent rack >0, actor rack has a legal bingo now, and at least two
guard-feasible top-six support plays (score >= static rank-one support
score); 60 roots `1318971001-1318972200` (first 60 valid in seed order).

For every guard-feasible action `a`, follow four plies in 12 common public
worlds. Candidate value replaces only the leave component:
`static_equity(a) + 20 * (P_actor_first(a) - P_rival_first(a))`. The binary
access comparator credits next-turn bingo access instead:
`static_equity(a) + 20 * (P_actor_access_next(a) - P_rival_access_reply(a))`
(access = a legal 7-tile play exists at that turn). Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1318990001-1318990060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1318975001-1318975120`
with `history>=2`, `bag>=20` (cap two per game; world seeds
`1318977001 + (game_seed-1318975001)*24 + ordinal*12 + w`). Target is the
realized three-class first-bingo outcome over the next four plies. The
mechanistic predictor is the world class frequency (smoothed +0.5 per class).
The independent comparator uses per-seat historical bingo hazards
(smoothed `(bingos+1)/(turns+20)` per seat from pre-snapshot history) in a
sequential competing-risks calculation over actor/rival/actor/rival turns.
Gates: mechanistic three-class log loss at least **3% lower** than the
comparator and transfer F (comparator/mechanistic multiclass Brier) **>1.0**.
If either fails, close fail without policy.

## Holdout screen

Selection worlds 12/root `1318976001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1318980001 + root_index*16 + w`. Evaluate candidate, binary
access comparator, static control, and native on every world: terminal
spread/MP, first-bingo class probabilities/outcome, and conversion.

Retained A144 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1318992001`, 20,000 resamples), candidate MP > native with paired MP CI
lower >0, and all 60 roots complete. Report class probabilities/outcomes,
spreads/MP, leave bands, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free bands in gap
`1318970403-1318992332`): roots `1318971001-1318972200`; transfer games
`1318975001-1318975120`; selection `1318976001-1318976720`; transfer worlds
`1318977001-1318978440`; evaluation `1318980001-1318980960`; native
`1318990001-1318990060`; bootstrap `1318992001`.
