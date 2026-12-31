# SPACE-138 forced short-play phase anticipation: preregistration

**Tree node:** SPACE-138 (parent A138), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-138 outcomes.

## Mechanism (frozen)

Frontier cells are empty squares orthogonally adjacent to occupied squares.
For each play, new frontier tiles are frontier cells created by its placements
relative to the pre-move frontier; recent frontier-per-tile is
`sum(new frontier)/sum(placements)` over the last six scoring plays (both
seats). A short play spends <=2 tiles (placements for plays, exchanged tiles
for exchanges, 0 for passes). Timing target T is the future own-turn index
(1..4, censored at 4) when two consecutive own plays spending <=2 first
complete. Trigger roots are the first turn in a fresh static-equity game with
`bag>=20`, recent frontier-per-tile <=1.25 over at least six prior scoring
(validity-calibrated before any policy outcome: a 100-game scan at bag>=20
gave median 1.375, q10 1.074, and zero turns at the original 0.5 threshold)
plays, and at least two guard-feasible top-six support plays (score >= static
rank-one support score); 60 roots `1321250001-1321251200` (first 60 valid).
Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow static continuation in 12 common
public worlds and measure T from the root actor's next own turns. Candidate
value replaces only the leave component:
`static_equity(a) + 3.0 * E[T(a)]` (reward delaying the forced short phase).
The occupied-fraction comparator is
`static_equity(a) + 3.0 * E[4 - 3*occupied_fraction_after_reply(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1321270001-1321270060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1321255001-1321255040` with
`bag>=20`, recent frontier-per-tile <=1.25 (cap three per game; world seeds
`1321257001 + (game_seed-1321255001)*36 + ordinal*12 + w`). Target is realized
T over the next four own turns (4 if censored/game ends first). The
mechanistic predictor is the mean T over 12 public worlds. The comparator is
`4 - 3*occupied_fraction` at the snapshot (occupied-cell fraction alone).
Gates: mechanistic MAE at least **10% lower** than the comparator and
transfer F (comparator/mechanistic MSE) **>1.0**. If either fails, close fail
without policy.

## Holdout screen

Selection worlds 12/root `1321256001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1321260001 + root_index*16 + w`. Evaluate candidate,
occupied-fraction comparator, static control, and native on every world:
terminal spread/MP, realized T, and short-phase rate (T<=2).

Retained A138 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1321272001`, 20,000 resamples), and all 60 roots complete. Report timing
errors, spreads/MP, T distributions, frontier-per-tile, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1321249434-1321273787`): roots `1321250001-1321251200`; transfer games
`1321255001-1321255040`; selection `1321256001-1321256720`; transfer worlds
`1321257001-1321258440`; evaluation `1321260001-1321260960`; native
`1321270001-1321270060`; bootstrap `1321272001`.
