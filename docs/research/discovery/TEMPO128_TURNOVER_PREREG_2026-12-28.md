# TEMPO-128 depleted-pool marginal draw pricing: preregistration

**Tree node:** TEMPO-128 (parent A128), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-128 outcomes.

## Mechanism (frozen)

Low-utility letters are natural letters with heuristic leave value <=0
(`TILE_LEAVE`). Duplicated low-utility share is the fraction of the public
unseen pool belonging to letter types with unseen count >=2 and leave <=0.
Roots are the first turn in a fresh static-equity game with `15<=bag<=40`,
duplicated low-utility share >=0.10 (validity-calibrated before any policy
outcome: a 200-game scan at bag 15–40 gave median share 0.061, q75 0.095,
q90 0.136, and 0 qualifying turns at the original 0.35), and at least two guard-feasible top-six
support plays (score >= static rank-one support score) whose draw lengths
(placements) span >=2; 60 roots `1378409001-1378410200` (first 60 valid).

For an action with kept rack K and ordered root draws (bag pop order),
marginal quality sums leave-value increments for draws 3–6:
`sum_{j=3..6} [leave(K+draws[:j]) - leave(K+draws[:j-1])]`. Candidate value
replaces only the leave component: `static_equity(a) + E[marginal_quality(a)]`
over 12 common selection worlds `1378416001 + root_index*12 + w`. The
constant-turnover comparator credits +1.0 per draw beyond the second (capped
at six draws) regardless of pool quality. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1378430001-1378430060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1378415001-1378415040` with
`15<=bag<=40`, duplicated low-utility share >=0.10, `history>=2`, and a play
move (cap three per game; world seeds
`1378417001 + (game_seed-1378415001)*36 + ordinal*12 + w`). Target is realized
marginal quality of the snapshot move's draws. The mechanistic predictor is
the mean over 12 public worlds (same static move, world draw order). The
constant-turnover comparator is `max(0, min(6, draws)-2) * 1.0`. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Disjoint evaluation worlds 16/root `1378420001 + root_index*16 + w`; evaluate
every support action by terminal spread under static continuation (16 worlds)
for top-choice regret, plus marginal quality for candidate/constant/control/
native. Depleted-pool roots are all trigger roots (bag<=40); the bag<=35
stratum is also reported.

Gates: candidate depleted-pool regret at least **5% lower** than the constant
turnover comparator; transfer F **>1.0**; retained A128 gates: candidate
depleted-pool regret lower than static control, candidate spread > static
control and > native in mean, paired candidate-minus-native spread bootstrap
95% CI lower >0 (seed `1378440001`, 20,000 resamples), and all 60 roots
complete. Report regret by stratum, spreads/MP, marginal qualities, depleted
shares, switches, and timing. If all gates pass add a default-off opt-in
SearchAgent option with parity/clean matched-clock tests; otherwise close
without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1378408538-1378449896`): roots `1378409001-1378410200`; transfer games
`1378415001-1378415040`; selection `1378416001-1378416720`; transfer worlds
`1378417001-1378418440`; evaluation `1378420001-1378420960`; native
`1378430001-1378430060`; bootstrap `1378440001`.
