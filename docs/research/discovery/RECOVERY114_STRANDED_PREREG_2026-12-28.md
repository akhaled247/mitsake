# RECOVERY-114 expensive-tile carrying-cost pricing: preregistration

**Tree node:** RECOVERY-114 (parent A114), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-114 outcomes.

## Mechanism (frozen)

Expensive tiles are natural tiles with face value >=8: `J:8, X:8, Q:10, Z:10`.
Trigger roots are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, initial rack contains at
least one expensive tile, and at least two guard-feasible top-six support
plays (score >= static rank-one support score) whose kept expensive face
points differ by at least 8 (one eligible action spends an eight-plus tile
another keeps). Initial rack leave-value bands `<0`, `[0,15)`, `>=15` are
recorded descriptively.

For every guard-feasible support action `a`, follow the next three own turns
in 12 common public worlds under static-equity continuation for both seats
(intervening replies and misses included; worlds shuffle the public unseen
multiset, weighting draws by multiplicity). `stranded_face_turns` sums the
expensive face points on the actor rack at the starts of those own turns;
tile exits through plays are profitable disposals and exchanges of expensive
tiles are forced dumps. Candidate value replaces only the leave component:
`static_equity(a) - 0.30 * E[stranded_face_turns(a)]` (0.30 points per
face-point-turn, matching the A114 scale for a 10-point tile held three
turns). Frozen control is the guard-feasible static-equity top.
Static-penalty comparator: `static_equity(a) - 0.90 * kept_expensive_face(a)`
(face value alone, assuming persistence). Native champion seeds
`1379860001-1379860060` are also compared.

Sale proceeds for a trajectory are the expensive face points played in the
root action plus the next three own turns; forced-dump face points are
expensive tiles exchanged away over the same span.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1379870001-1379870040` with
expensive face points >0, `history>=2`, `bag>=8`, and a current plus two
future own turns in the actual game (cap three per game; world seeds
`1379871001 + (game_seed-1379870001)*36 + ordinal*12 + w`). Realized target is
the sum of expensive face points at those three actual own-turn starts. The
mechanistic predictor is the mean over 12 public worlds followed under static
continuation; the static predictor is `3.0 * current_expensive_face`.
Transfer F = `MSE(static) / MSE(mechanistic)`. If F <= 1, close fail without
the policy stage.

## Holdout screen

60 fresh roots `1379834001-1379839999` (first 60 valid in seed order;
amended before any policy outcome was inspected: the initial 1,200-seed band
yielded only 42 valid trigger roots, so the band was extended into the unused
collision-free gap; selection/evaluation/native bands unchanged and disjoint);
selection worlds 12/root `1379840001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1379850001 + root_index*16 + w`. Evaluate candidate, static
control, static-penalty control, and native on every world: terminal
spread/MP under static continuation plus stranded face-turns, sale proceeds,
and forced-dump face points over the root action and next three own turns.

Gates: candidate stranded face-turns at least **10% lower** than the frozen
static-equity control; transfer F **>1.0**; candidate sale proceeds not lower
than static control; candidate stranded not greater than the static-penalty
control; retained A114 gates: candidate spread > static control and > native
in mean, paired candidate-minus-native spread bootstrap 95% CI lower >0
(seed `1379880001`, 20,000 resamples), candidate MP > static control, and all
60 roots complete. Report spreads/MP, stranded/proceeds/forced metrics, leave
bands, switches, and timing. If all gates pass add a default-off opt-in
SearchAgent option with parity/clean matched-clock tests; otherwise close
without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1379833704-1379891211`): roots `1379834001-1379839999`; selection
`1379840001-1379840720`; evaluation `1379850001-1379850960`; native
`1379860001-1379860060`; transfer games `1379870001-1379870040`; transfer
worlds `1379871001-1379872440`; bootstrap `1379880001`.
