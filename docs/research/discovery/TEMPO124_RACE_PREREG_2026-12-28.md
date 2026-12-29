# TEMPO-124 scarce-tile first-draw race pricing: preregistration

**Tree node:** TEMPO-124 (parent A124), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-124 outcomes.

## Mechanism (frozen)

Scarce tile: the blank if exactly one is unseen, else the first of Q/Z/J/X
with exactly one unseen copy. Race value for a trajectory: the seat that first
draws the scarce tile (a rival already holding it in the sampled world wins
the race before any draw) earns conversion surplus
`max(0, score - 25)` if its next own play uses the scarce tile, else 0; value
is signed +surplus for the root actor, -surplus for the rival. Trigger roots
are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, a scarce tile exists, at least
two guard-feasible top-six support plays (score >= static rank-one support
score), and eligible draw lengths (placements) span >=2. Initial leave-value
bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

Candidate value replaces only the leave component:
`static_equity(a) + E[race_value(a)]` over 12 common selection worlds
`1380911001 + root_index*12 + w` followed under static-equity continuation.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1380930001-1380930060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1380910001-1380910040` with
`history>=2`, `bag>=8`, and a scarce tile (cap three per game; world seeds
`1380912001 + (game_seed-1380910001)*36 + ordinal*12 + w`). Target is realized
signed race value from the snapshot under the actual game. The mechanistic
predictor is the mean race value over 12 public worlds. The independent-
enumeration comparator ignores rival-held probability and sequential race
repositioning: `30 * (p_actor - p_rival)` with `p_actor = d_actor/U` and
`p_rival = (1-p_actor) * d_rival_mean/(U-d_actor)` from snapshot draw lengths
and unseen total U. Gates: mechanistic MAE at least **5% lower** than the
comparator and transfer F (comparator/mechanistic MSE) **>1.0**. If either
fails, close fail without policy.

## Holdout screen

60 fresh roots `1380905001-1380906200` (first 60 valid in seed order);
selection worlds above; disjoint evaluation worlds 16/root
`1380920001 + root_index*16 + w`. Evaluate candidate, static control, and
native on every world: terminal spread/MP and realized race value.

Retained A124 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1380940001`, 20,000 resamples), candidate race value not lower than static
control, and all 60 roots complete. Report MAE/F, spreads/MP, race values,
scarce tile, draw-length spans, leave bands, switches, and timing. If all
gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1380904131-1380943066`): roots `1380905001-1380906200`; transfer games
`1380910001-1380910040`; selection `1380911001-1380911720`; transfer worlds
`1380912001-1380913440`; evaluation `1380920001-1380920960`; native
`1380930001-1380930060`; bootstrap `1380940001`.
