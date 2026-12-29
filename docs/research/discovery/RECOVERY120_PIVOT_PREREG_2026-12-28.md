# RECOVERY-120 stem pivot lower-quartile pricing: preregistration

**Tree node:** RECOVERY-120 (parent A120), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-120 outcomes.

## Mechanism (frozen)

One-draw completion probability for a kept rack is the exact refill
expectation (draw 1 from the public unseen pool, multiplicity-weighted) of the
indicator that the best legal play on the current board scores >=25; for a
full seven-tile rack (transfer snapshots) the probe swaps one tile for the
drawn tile, averaged over positions.
Trigger roots are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at least two guard-feasible
top-six support plays (score >= static rank-one support score), and an
equal-size kept-rack group (same kept tile count, distinct kept multisets)
whose one-draw completion probabilities span >=0.10 with maximum >=0.20.
Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible support action `a`, follow the next two own turns in
12 common public worlds under static-equity continuation for both seats
(intervening replies included) and take the 25th percentile of per-world
next-two-turn actor points (bad-draw pivot value, versus the raw mean).
Candidate value replaces only the leave component:
`static_equity(a) + Q1_next2_points(a)`. Frozen control is the guard-feasible
static-equity top. Native champion seeds `1318770001-1318770060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1318755001-1318755040` with
`history>=2`, `bag>=8`, and a current plus two future own turns (cap three per
game; world seeds `1318756001 + (game_seed-1318755001)*36 + ordinal*12 + w`).
Realized target is actor points over the next two own turns after the snapshot
turn in the actual game. The mechanistic predictor is the mean over 12 public
worlds followed under static continuation. The raw-count comparator is
`80 * one_draw_completion_probability(snapshot rack)`. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1318743001-1318744200` (first 60 valid in seed order);
selection worlds 12/root `1318750001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1318760001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP and next-two-turn
actor points.

Gates: lower-quartile (25th percentile across roots of per-root mean
next-two-turn points) candidate minus static control at least **+2.0 points**;
transfer F **>1.0**; retained A120 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1318780001`, 20,000 resamples), and all 60 roots complete.
Report mean/Q1 next-two points, spreads/MP, completion probabilities, leave
bands, switches, and timing. If all gates pass add a default-off opt-in
SearchAgent option with parity/clean matched-clock tests; otherwise close
without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1318742668-1318781936`): roots `1318743001-1318744200`; selection
`1318750001-1318750720`; transfer games `1318755001-1318755040`; transfer
worlds `1318756001-1318757440`; evaluation `1318760001-1318760960`; native
`1318770001-1318770060`; bootstrap `1318780001`.
