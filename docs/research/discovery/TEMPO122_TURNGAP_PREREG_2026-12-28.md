# TEMPO-122 scoring-turn differential pace pricing: preregistration

**Tree node:** TEMPO-122 (parent A122), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-122 outcomes.

## Mechanism (frozen)

A scoring turn is a move scoring >0. From a state, pace simulation alternates
seats sampling each seat's empirical joint history categories
`(tiles_used, scoring, is_exchange)` (+0.5 smoothing per observed category
plus pass), updates bag/rack sizes (plays draw `min(used, bag)`; exchanges
require bag>=7 else become passes; zero-score turns counter resets on scoring
plays), counts scoring-turn differential (actor minus opponent) through
settlement (bag exhausted with a rack emptied, or six consecutive zero
turns), and stops below bag 7 only via the rack/zero rules above. The
mechanistic prediction is the mean differential over 64 simulations. The
mean-consumption comparator replaces each seat's distribution by its rounded
mean tiles used and majority scoring flag (single deterministic trajectory).

Transfer snapshots are own turns in 40 fresh static games
`1368355001-1368355040` with `10<=bag<=30`, `history>=2` (cap three per game;
simulation seeds `1368357001 + snapshot_ordinal*64 + s`). Target is the actual
future scoring-turn differential from the snapshot turn through settlement.
Gates: mechanistic MAE at least **5% lower** than the mean-consumption
comparator and transfer F (comparator/mechanistic MSE) **>1.0**. If either
fails, close fail without policy.

## Holdout screen

Roots are the first turn in a fresh static game with `20<=bag<=30` and at
least two guard-feasible top-six support plays (score >= static rank-one
support score); 60 roots `1368350001-1368351200` (first 60 valid in seed
order). Candidate value replaces only the leave component:
`static_equity(a) + 10 * E[turn_diff(a)]`, where `turn_diff` averages 32 pace
simulations per selection world (12 worlds/root
`1368356001 + root_index*12 + w`) after candidate/max-score reply, with
per-seat category distributions updated by the root and reply moves. Frozen
control is the guard-feasible static-equity top; native champion seeds
`1368370001-1368370060` are compared. Evaluation worlds 16/root
`1368365001 + root_index*16 + w` under static continuation to settlement,
also recording realized scoring-turn differential.

Retained A122 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1368380001`, 20,000 resamples), candidate realized turn differential not
lower than static control, and all 60 roots complete. Report MAE/F,
spreads/MP, turn differentials, switches, bag/lead at root, and timing. If
all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1368349697-1368393038`): roots `1368350001-1368351200`; transfer games
`1368355001-1368355040`; selection `1368356001-1368356720`; transfer sim
seeds `1368357001-1368364680`; evaluation `1368365001-1368365960`; native
`1368370001-1368370060`; bootstrap `1368380001`.
