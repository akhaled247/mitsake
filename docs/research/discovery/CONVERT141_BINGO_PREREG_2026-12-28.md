# CONVERT-141 bingo surplus relative to replaced play: preregistration

**Tree node:** CONVERT-141 (parent A141), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-141 outcomes.

## Mechanism (frozen)

At an actor turn, incremental bingo value D is
`best(score+KLV leave over 7-tile plays) - best(score+KLV leave over ordinary
(<7-tile) plays)`, undefined if either class is empty. Trigger roots are a
fixed board cohort: static-equity prefixes plies cycling `(3,5,7,9,11,13)`,
`bag>=20`, opponent rack >0, at least two guard-feasible top-six support plays
(score >= static rank-one support score), and eligible kept sizes include
both >=5 and <=4. Initial leave-value bands `<0`, `[0,15)`, `>=15` are
recorded descriptively.

For every guard-feasible action `a`, follow the opponent reply in 12 common
public worlds and measure D at the actor's next turn (0 when undefined).
Candidate value replaces only the leave component:
`static_equity(a) + E[D_next(a)]`. The fixed-bonus comparator credits access
instead of surplus: `static_equity(a) + 50 * P(bingo accessible next turn)`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1325130001-1325130060` are compared.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1325115001-1325115120`
with `history>=2`, `bag>=20` whose next own turn has both a bingo and an
ordinary play (cap two per game; world seeds
`1325117001 + (game_seed-1325115001)*24 + ordinal*12 + w`). Target is realized
D at that next own turn. The mechanistic predictor is the mean D over worlds
where defined (comparator value if none). The fixed-bonus comparator is D at
the snapshot when defined there, else 50.0 (binary access at the snapshot,
ignoring reply/refill transition). Gates: mechanistic MAE at least **5%
lower** than the comparator and transfer F (comparator/mechanistic MSE)
**>1.0**. If either fails, close fail without policy.

## Holdout screen

60 fresh roots `1325110001-1325111200` (first 60 valid in seed order);
selection worlds 12/root `1325116001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1325120001 + root_index*16 + w`. Evaluate candidate,
fixed-bonus comparator, static control, and native on every world: terminal
spread/MP, realized D_next (0 when undefined), and bingo access rate at the
next turn.

Retained A141 gates: candidate spread > static control and > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1325132001`, 20,000 resamples), and all 60 roots complete. Report D/access,
spreads/MP, leave bands, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1325108825-1325132500`): roots `1325110001-1325111200`; transfer games
`1325115001-1325115120`; selection `1325116001-1325116720`; transfer worlds
`1325117001-1325118440`; evaluation `1325120001-1325120960`; native
`1325130001-1325130060`; bootstrap `1325132001`.
