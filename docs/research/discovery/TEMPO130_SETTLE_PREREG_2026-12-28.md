# TEMPO-130 scoreless-settlement counter propagation: preregistration

**Tree node:** TEMPO-130 (parent A130), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-130 outcomes.

## Mechanism (frozen)

Termination risk from a state is the fraction of 12 public worlds (static
continuation, candidate/root move first where applicable) in which the game
ends within 4 plies, with the engine zero counter propagated through
pass/exchange/scoring actions and settlement scored by the engine. Deterministic
settlement fixtures are snapshots with zero streak 5 and legal maximum 0 (no
scoring play exists): the mechanistic prediction must be exactly 1.

Roots are the first turn in a fresh static-equity game with zero streak >=2,
`bag>=8`, legal maximum <20 (blocked board), and at least two guard-feasible
top-six support plays (score >= static rank-one support score); 60 roots
`1309645001-1309652000` (first 60 valid in seed order). Candidate value
replaces only the leave component:
`static_equity(a) - 20 * termination_risk(a)` over 12 selection worlds
`1309656001 + root_index*12 + w`. Frozen control is the guard-feasible
static-equity top. Native champion seeds `1309670001-1309670060` are compared.
Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1309655001-1309655120`
with zero streak >=1, `bag>=8`, legal maximum <20 (cap two per game; world
seeds `1309657001 + (game_seed-1309655001)*24 + ordinal*12 + w`). Target is
whether the actual game ends within 4 plies of the snapshot. The mechanistic
predictor is the world termination fraction. The comparator ignores the
counter transition: `p = ((streak+1)/6)^2` clipped to [0,1]. Gates:
mechanistic Brier at least **3% lower** than the comparator, transfer F
(comparator/mechanistic Brier) **>1.0**, and every deterministic fixture
(streak 5, legal maximum 0) predicted exactly 1. If any gate fails, close
fail without policy.

## Holdout screen

Disjoint evaluation worlds 16/root `1309660001 + root_index*16 + w`.
Evaluate candidate, static control, and native on every world: terminal
spread/MP (engine settlement including unspent tiles) and termination risk.

Retained A130 gates: candidate MP > native in mean with paired
candidate-minus-native MP bootstrap 95% CI lower >0 (seed `1309680001`,
20,000 resamples), and all 60 roots complete. Report Brier/F, fixtures,
spreads/MP, termination risks, zero streak/bag at root, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1309644645-1309694494`): roots `1309645001-1309652000`; transfer games
`1309655001-1309655120`; selection `1309656001-1309656720`; transfer worlds
`1309657001-1309658440`; evaluation `1309660001-1309660960`; native
`1309670001-1309670060`; bootstrap `1309680001`.
