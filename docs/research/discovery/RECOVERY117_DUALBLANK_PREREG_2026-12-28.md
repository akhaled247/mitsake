# RECOVERY-117 second-blank congestion pricing: preregistration

**Tree node:** RECOVERY-117 (parent A117), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-117 outcomes. A117's later-turn census found only
2/1000 natural opportunities; the material difference here is the first-turn
dual-blank deal cohort below.

## Mechanism (frozen)

Cohort: fresh static-equity games scanned to their first qualifying
dual-blank turn (amended before any policy outcome was inspected: a
first-turn holder-deal cohort yielded only 10 valid roots in 30,000 seeds and
a four-own-turn holder search 13/263 holder games, whereas the full-game
first-qualifying-turn cohort yields 23 valid roots per 3,000 games in a
validity-only scan). At each own turn with `bag>=20` where the actor rack
holds both blanks, support is the frozen top-six play support; eligible
actions score >= static rank-one support score. Trigger requires eligible
blank counts to include both 0 (preserve both) and at least 1 (cash at least
one). Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded
descriptively.

Blank surplus (as RECOVERY-116): per actor turn, exercising a blank earns
`play_score - best_blank_preserving_score`; exchanging a blank earns -20 per
blank; each blank still held at horizon end adds +10. Horizon is the root turn
plus the next three own turns under static-equity continuation in common
public worlds (intervening replies included). `dual_blocked_turns` counts
next-three own turns starting with both blanks held while the static move uses
no blank. `three_turn_net` is actor scores over the horizon minus intervening
opponent scores.

Candidate value replaces only the blank leave component and charges second-
blank congestion: `static_equity(a) - 10*kept_blanks(a) + E[blank_surplus(a)]
- 3.0 * E[dual_blocked_turns(a)]` over 12 selection worlds. Additive wildcard
comparator drops the congestion term. Frozen control is the guard-feasible
static-equity top. Native champion seeds `1387660001-1387660060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1387648801-1387648840`
whose rack holds at least one blank, `history>=2`, `bag>=8`, with a current
plus four future own turns (cap three per game; world seeds
`1387652001 + (game_seed-1387648801)*36 + ordinal*12 + w`). Realized target is
blank surplus over the current plus next three own turns plus 10 per blank at
the following own-turn start. Mechanistic predictor: mean over 12 public
worlds. Additive predictor: `10 * current_blank_count` (each blank valued
independently as held). Transfer F = `MSE(additive) / MSE(mechanistic)`. If
F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1387617001-1387647000` (first 60 valid games with a qualifying
dual-blank turn in seed order); selection worlds 12/root `1387648001 + root_index*12 + w`; disjoint
evaluation worlds 16/root `1387650001 + root_index*16 + w`. Evaluate
candidate, additive comparator, static control, and native: terminal
spread/MP, three-turn net, blank surplus, and dual-blocked turns.

Gates: candidate minus static-control three-turn net at least **+2.0 points
per dual-blank root**; transfer F **>1.0**; retained A117 gates: dual-blank
continuation value up (the three-turn-net gate) and overall spread
nonnegative versus frozen control (candidate mean spread >= static control),
and all 60 roots complete. Report nets/surpluses by component, spreads/MP,
blocked turns, holder seat, leave bands, switches, and timing. If all gates
pass add a default-off opt-in SearchAgent option with parity/clean
matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1387615540-1387663081`): roots `1387617001-1387647000`; selection
`1387648001-1387648720`; transfer games `1387648801-1387648840`; evaluation
`1387650001-1387650960`; transfer worlds `1387652001-1387653440`; native
`1387660001-1387660060`; bootstrap `1387662001`.
