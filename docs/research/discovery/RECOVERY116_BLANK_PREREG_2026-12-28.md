# RECOVERY-116 held-blank exercise timing: preregistration

**Tree node:** RECOVERY-116 (parent A116), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-116 outcomes.

## Mechanism (frozen)

Blank surplus over an actor-turn horizon: at each actor turn, if the chosen
play uses a blank, surplus is `play_score - best_blank_preserving_score`
(best legal play score using no blank on that rack/board; 0 if none, since
exchange/pass scores 0); if a chosen exchange discards a blank, surplus is
`-20` per blank exchanged; otherwise 0. At horizon end, each blank still on
the actor rack adds `+10` (unused-blank option value). Policy horizon is the
root turn plus the next three own turns under static-equity continuation
(intervening replies and misses included; worlds shuffle the public unseen
multiset). Transfer horizon is the snapshot turn plus the next three own
turns.

Trigger roots are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, initial rack contains at least
one blank, at least two guard-feasible top-six support plays (score >= static
rank-one support score), and eligible plays include both blank-using and
blank-preserving alternatives. Initial leave-value bands `<0`, `[0,15)`,
`>=15` are recorded descriptively.

Candidate value replaces only the blank leave component:
`static_equity(a) - 10 * kept_blank_count(a) + E[blank_surplus(a)]` over 12
common selection worlds (root-turn surplus uses the root
best-blank-preserving score; later turns use each world's static move).
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1377251001-1377251060` are also compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1377270001-1377270040` whose
rack holds a blank, with `history>=2`, `bag>=8`, and a current plus four
future own turns in the actual game (cap three per game; world seeds
`1377271001 + (game_seed-1377270001)*36 + ordinal*12 + w`). Realized target is
blank surplus over the current plus next three own turns plus `10` per blank
at the following own-turn start. The mechanistic predictor is the mean over
12 public worlds; the timeless static predictor is `10 * current_blank_count`
(held unused, no exercise timing). Transfer F =
`MSE(static) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1377236001-1377246000` (first 60 valid in seed order; amended before any policy outcome was
inspected: the initial 3,000-seed root band yielded only 37 valid roots, so
the root band was extended to 10,000 seeds and the selection/evaluation/
native bands shifted within the same collision-free gap, all disjoint;
transfer and bootstrap bands unchanged);
selection worlds 12/root `1377247001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1377249001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP under static
continuation, policy-horizon blank surplus, and blank-free turns over the
next three own turns.

Gates: candidate minus static-control blank surplus at least **+1.0 point per
eligible root**; transfer F **>1.0**; retained A116 gates: candidate spread >
static control and > native in mean, paired candidate-minus-native spread
bootstrap 95% CI lower >0 (seed `1377280001`, 20,000 resamples), candidate
blank-free future turns at least control, candidate MP not lower than static
control, and all 60 roots complete. Report surplus by component (exercise vs
unused), spreads/MP, blank-free turns, leave bands, switches, and timing. If
all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1377235623-1377286315`): roots `1377236001-1377246000`; selection
`1377247001-1377247720`; evaluation `1377249001-1377249960`; native
`1377251001-1377251060`; transfer games `1377270001-1377270040`; transfer
worlds `1377271001-1377272440`; bootstrap `1377280001`.
