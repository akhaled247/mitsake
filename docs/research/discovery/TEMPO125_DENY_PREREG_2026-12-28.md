# TEMPO-125 rival refill denial at low bag: preregistration

**Tree node:** TEMPO-125 (parent A125), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-125 outcomes.

## Mechanism (frozen)

Roots are the first turn in a fresh static-equity game with `7<=bag<=14` and
at least two guard-feasible top-six support plays (score >= static rank-one
support score); 60 roots `1349741001-1349742200` (first 60 valid in seed
order). For every guard-feasible action `a`, follow root + opponent reply +
next actor turn + next opponent turn in 12 common public worlds under
static-equity continuation. `opp_next2` is the opponent's points over their
next two turns; `own_shortfall` is tiles the actor wanted to draw on their
next turn but could not because the bag was exhausted (charged at 2 points
per tile, the shortened-runway cost). Candidate value replaces only the leave
component: `static_equity(a) - E[opp_next2(a)] - 2.0 * E[own_shortfall(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1349760001-1349760060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1349745001-1349745040` with
`7<=bag<=14`, `history>=2` (cap three per game; world seeds
`1349747001 + (game_seed-1349745001)*36 + ordinal*12 + w`). Target is opponent
points over their next two turns in the actual game (fewer if it ends). The
mechanistic predictor is the mean over 12 public worlds followed under static
continuation (truncation applied). The persistent-pace comparator is
`2 * opponent_mean_score_per_turn` from pre-snapshot history (ignoring the
truncation transition). Transfer F = `MSE(comparator) / MSE(mechanistic)`.
If F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1349746001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1349750001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP, opponent next-two
points, and own shortfall tiles.

Gates: candidate opponent next-two points at least **1.0 point lower** than
static control (net of the own-shortfall charge in the value); transfer F
**>1.0**; retained A125 gates: candidate spread > static control and > native
in mean, paired candidate-minus-native spread bootstrap 95% CI lower >0
(seed `1349770001`, 20,000 resamples), and all 60 roots complete. Report
rival points/shortfalls, spreads/MP, leave bands, switches, bag at root, and
timing. If all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1349740595-1349783516`): roots `1349741001-1349742200`; transfer games
`1349745001-1349745040`; selection `1349746001-1349746720`; transfer worlds
`1349747001-1349748440`; evaluation `1349750001-1349750960`; native
`1349760001-1349760060`; bootstrap `1349770001`.
