# TEMPO-126 lead-state pace survival pricing: preregistration

**Tree node:** TEMPO-126 (parent A126), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-126 outcomes.

## Mechanism (frozen)

Pace simulation from a state (bag, actor to move, rack sizes, current margin)
samples each seat's empirical joint history categories
`(tiles_used, score, is_exchange)` (+0.5 smoothing per observed category plus
pass), alternates turns updating bag/racks (plays draw `min(used, bag)`;
exchanges require bag>=7 else pass; zero counter resets on scoring plays)
until a rack empties with bag exhausted or six consecutive zero turns. Final
margin is current margin plus simulated signed scores (no unspent-tile
adjustment in the predictor). Lead-loss probability is the fraction of
simulations ending behind, plus half the tied fraction. The comparator
ignores the transition: `p_loss = 1 / (1 + exp(margin / (6 + 0.35*bag)))`.

Transfer snapshots are own turns in 40 fresh static games
`1308250001-1308250040` with actor ahead 15–50, `12<=bag<=35`, `history>=2`
(cap three per game; simulation seeds
`1308252001 + snapshot_ordinal*64 + s`). Target is lead-loss outcome
(1 loss, 0.5 tie, 0 win for the snapshot actor). Gates: mechanistic Brier at
least **3% lower** than the comparator and transfer F
(comparator/mechanistic Brier) **>1.0**. If either fails, close fail without
policy.

## Holdout screen

Roots are the first turn in a fresh static game with actor ahead 15–50,
`12<=bag<=35`, and at least two guard-feasible top-six support plays (score >=
static rank-one support score); 60 roots `1308247001-1308248200` (first 60
valid in seed order). Candidate value replaces only the leave component:
`static_equity(a) + 30 * p_win(a)`, where `p_win` averages 32 pace simulations
per selection world (12 worlds/root `1308251001 + root_index*12 + w`) after
candidate/max-score reply, with per-seat category distributions updated by
the root and reply moves. Frozen control is the guard-feasible static-equity
top; native champion seeds `1308270001-1308270060` are compared. Evaluation
worlds 16/root `1308260001 + root_index*16 + w` under static continuation to
settlement (engine unspent adjustments included in spreads/MP).

Retained A126 gates: candidate MP > native in mean with paired
candidate-minus-native MP bootstrap 95% CI lower >0 (seed `1308280001`,
20,000 resamples), and all 60 roots complete. Report Brier/F, spreads/MP,
win probabilities, lead/bag at root, switches, and timing. If all gates pass
add a default-off opt-in SearchAgent option with parity/clean matched-clock
tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1308246436-1308287637`): roots `1308247001-1308248200`; transfer games
`1308250001-1308250040`; selection `1308251001-1308251720`; transfer sim
seeds `1308252001-1308259680`; evaluation `1308260001-1308260960`; native
`1308270001-1308270060`; bootstrap `1308280001`.
