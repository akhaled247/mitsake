# CONVERT-143 bingo-footprint fragility pricing: preregistration

**Tree node:** CONVERT-143 (parent A143), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-143 outcomes.

## Mechanism (frozen)

Bingo footprints are placement-cell sets of legal 7-tile plays. A state is
fragile when footprints exist and their common intersection is nonempty (one
reply covering a common cell can kill every footprint). Roots are the first
turn in a fresh static-equity game with `bag>=20`, a fragile state (rack size
7), and at least two guard-feasible top-six support plays (score >= static
rank-one support score); 60 roots `1300201001-1300204000` (first 60 valid in
seed order). Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded
descriptively.

For every guard-feasible action `a`, follow the opponent reply and the next
two own turns in 12 common public worlds under static-equity continuation.
Conversion is whether the actor's static move on either of those next two own
turns is a bingo (7 placements). Candidate value replaces only the leave
component: `static_equity(a) + 20 * P_convert(a)`. The count-based
independence comparator is
`static_equity(a) + 20 * E[1 - (1-0.25)^n_next(a)]`, where `n_next` is the
bingo-footprint count at the actor's next turn in the same world. Frozen
control is the guard-feasible static-equity top. Native champion seeds
`1300220001-1300220060` are compared.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1300205001-1300205120`
with `history>=2`, `bag>=20`, rack size 7, and fragile bingo footprints (cap
two per game; world seeds
`1300207001 + (game_seed-1300205001)*24 + ordinal*12 + w`). Target is realized
conversion (static bingo on either of the next two own turns; 0 if the game
ends first). The mechanistic predictor is the mean conversion indicator over
12 public worlds. The independence comparator is
`1 - (1-0.25)^n_snapshot` from the snapshot footprint count. Gates:
mechanistic Brier at least **5% lower** than the comparator and transfer F
(comparator/mechanistic Brier) **>1.0**. If either fails, close fail without
policy.

## Holdout screen

Selection worlds 12/root `1300206001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1300210001 + root_index*16 + w`. Evaluate candidate,
independence comparator, static control, and native on every world: terminal
spread/MP, realized conversion, and bingo-footprint counts.

Retained A143 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1300230001`, 20,000 resamples), candidate conversion not lower than static
control, and all 60 roots complete. Report conversion/Brier, spreads/MP,
footprint counts, leave bands, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1300200241-1300238160`): roots `1300201001-1300204000`; transfer games
`1300205001-1300205120`; selection `1300206001-1300206720`; transfer worlds
`1300207001-1300208440`; evaluation `1300210001-1300210960`; native
`1300220001-1300220060`; bootstrap `1300230001`.
