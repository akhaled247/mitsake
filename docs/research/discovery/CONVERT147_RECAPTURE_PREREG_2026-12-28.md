# CONVERT-147 immediate-recapture charge after a bingo: preregistration

**Tree node:** CONVERT-147 (parent A147), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-147 outcomes.

## Mechanism (frozen)

Trigger roots are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, a legal bingo now, and at
least two guard-feasible top-six support plays (score >= static rank-one
support score) including at least one eligible bingo and one eligible
non-bingo; 60 roots `1384035101-1384037000` (first 60 valid in seed order;
root band extended before any policy outcome from `1384036300` for yield).

For every guard-feasible action `a`, follow the immediate opponent max-score
reply in 12 common public worlds (same plausible rival holdings for every
action). The ordinary reference action is the best-static-equity eligible
non-bingo play. Incremental recapture of a bingo `a` is
`mean opponent reply points after a - mean opponent reply points after the
reference`; only that increment is charged. Candidate value replaces only the
leave component: `static_equity(a) - incremental_recapture(a)` for bingo
actions, `static_equity(a)` for non-bingo actions. The binary-access
comparator credits bingo existence instead:
`static_equity(a) + 20 * is_bingo(a)`. Frozen control is the guard-feasible
static-equity top. Native champion seeds `1384043001-1384043060` are compared.
Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1384037001-1384037120`
with `history>=2`, `bag>=20`, rack size 7, a legal bingo now, and at least
two eligible support plays (cap two per game; amended before any policy
outcome: requiring eligible bingo plus non-bingo at the snapshot yielded
only 4 snapshots in 120 games, so the mixed-support requirement was dropped
for transfer snapshots and the candidate charge falls back to zero when no
eligible non-bingo reference exists; world seeds
`1384039001 + (game_seed-1384037001)*24 + ordinal*12 + w`). Target is realized
net points through the immediate reply in the actual game (actor move points
minus opponent reply points over the next two plies). The mechanistic
predictor is the mean net-through-reply of the candidate-chosen action over
the 12 worlds; the comparator is the mean net-through-reply of the
static-equity-top action on the same worlds. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1384038001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1384041001 + root_index*16 + w`. Evaluate candidate, binary
comparator, static control, and native on every world: terminal spread/MP and
net points through the immediate reply.

Gates: candidate net points through reply at least **2.0 points above** static
control (the node recapture gain at matched bingo availability); transfer F
**>1.0**; retained A147 gates: candidate MP > native with paired
candidate-minus-native MP bootstrap 95% CI lower >0 (seed `1384044001`,
20,000 resamples); candidate spread > static control and > native in mean
with paired spread CI lower >0; all 60 roots complete. Report net/recapture,
spreads/MP, leave bands, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1384034952-1384058502`): roots `1384035101-1384037000`; transfer games
`1384037001-1384037120`; selection `1384038001-1384038720`; transfer worlds
`1384039001-1384040440`; evaluation `1384041001-1384041960`; native
`1384043001-1384043060`; bootstrap `1384044001`.
