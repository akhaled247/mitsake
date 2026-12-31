# TEMPO-121 last-full-refill pace simulation: preregistration

**Tree node:** TEMPO-121 (parent A121), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-121 outcomes.

## Mechanism (frozen)

Draw count for a move is placements for plays, exchanged tiles for exchanges,
0 for passes. A full refill event is a play of 7 tiles with bag>=7 before the
draw; the label is the seat of the last such event in the game. Pace
simulation from a state (bag B, actor to move, per-seat empirical draw-count
distributions from game history with +1 smoothing over 0..7) alternates seats
sampling draw counts, truncates draws at the bag, records the last full
refill seat, and stops once the bag falls below 7. Mechanistic probability is
the fraction of 64 simulations whose last full refill seat is the actor.
The mean-consumption comparator instead replaces each seat's distribution by
its rounded mean (single deterministic trajectory, probability 1/0).

Transfer snapshots are own turns in 40 fresh static games
`1348450001-1348450040` with `8<=bag<=24`, `history>=2` (cap three per game;
simulation seeds `1348452001 + snapshot_ordinal*64 + s`). Target is whether
the snapshot actor is the game's last-full-refill seat (games with no full
refill are excluded). Gates: mechanistic Brier at least **5% lower** than the
mean-consumption comparator and transfer F (comparator/mechanistic Brier)
**>1.0**. If either fails, close fail without policy.

## Holdout screen

Roots are the first turn in a fresh static game with `20<=bag<=24` and at
least two guard-feasible top-six support plays (score >= static rank-one
support score); 60 roots `1348446001-1348447200` (first 60 valid in seed
order). Candidate value replaces only the leave component:
`static_equity(a) + 20 * p_actor_last_full(a)`, where `p` averages 32 pace
simulations per selection world (12 worlds/root
`1348451001 + root_index*12 + w`) after candidate/max-score reply, with
per-seat draw distributions updated by the root and reply draws. Frozen
control is the guard-feasible static-equity top; native champion seeds
`1348470001-1348470060` are compared. Evaluation worlds 16/root
`1348460001 + root_index*16 + w` under static continuation to settlement
(unspent-tile adjustments included by the engine).

Retained A121 gates: candidate MP > native in mean with paired
candidate-minus-native MP bootstrap 95% CI lower >0 (seed `1348480001`,
20,000 resamples), and all 60 roots complete. Report Brier/F, spreads/MP,
predicted probabilities, switches, bag/lead at root, and timing. If all gates
pass add a default-off opt-in SearchAgent option with parity/clean
matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1348445332-1348486947`): roots `1348446001-1348447200`; transfer games
`1348450001-1348450040`; selection `1348451001-1348451720`; transfer sim
seeds `1348452001-1348459680`; evaluation `1348460001-1348460960`; native
`1348470001-1348470060`; bootstrap `1348480001`.
