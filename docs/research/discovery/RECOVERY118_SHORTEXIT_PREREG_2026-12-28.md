# RECOVERY-118 short-exit survival pricing: preregistration

**Tree node:** RECOVERY-118 (parent A118), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-118 outcomes.

## Mechanism (frozen)

A short exit at an actor turn is a legal play using 2 or 3 tiles on the current
board/rack (enumerated with `native_list_plays`). A forced sub-15 disposal is
an actor turn whose static move is pass/exchange or scores <15. Trigger roots
are a fixed board cohort: static-equity prefixes plies cycling
`(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at least two guard-feasible
top-six support plays (score >= static rank-one support score), and eligible
kept racks (against the root board) include both zero short exits and at least
one short exit — the shared-tile fragility margin. Root short-exit count,
max shared-tile share across root short plays, and initial leave-value bands
`<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible support action `a`, follow the next three own turns
in 12 common public worlds under static-equity continuation for both seats
(intervening replies included). `no_exit_turns` counts own turns whose start
rack/board has zero short exits. Candidate value replaces only the leave
component: `static_equity(a) - 3.0 * E[no_exit_turns(a)]`. Frozen control is
the guard-feasible static-equity top. Native champion seeds
`1347010001-1347010060` are also compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1347020001-1347020040` with
`history>=2`, `bag>=8`, a current plus two future own turns, and fragile exits
(short-exit count <=3 or max shared-tile share >=0.5; cap three per game;
world seeds `1347021001 + (game_seed-1347020001)*36 + ordinal*12 + w`).
Realized target is forced sub-15 disposals over those three actual own
turns. The mechanistic predictor is the mean over 12 public worlds followed
under static continuation. The expected-count comparator is
`max(0, 3 - current_short_exit_count)`. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1346984001-1346985200` (first 60 valid in seed order);
selection worlds 12/root `1346990001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1347000001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP, forced sub-15
disposals, no-exit turns, and mean short-exit count over the next three own
turns.

Gates: candidate forced sub-15 disposals at least **10% lower** than the
frozen static-equity control; transfer F **>1.0**; retained A118 gates:
candidate spread > static control and > native in mean, paired
candidate-minus-native spread bootstrap 95% CI lower >0 (seed `1347025001`,
20,000 resamples), and all 60 roots complete. Report disposals/no-exit/short
counts, spreads/MP, shared-tile diagnostics, leave bands, switches, and
timing. If all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1346983146-1347026875`): roots `1346984001-1346985200`; selection
`1346990001-1346990720`; evaluation `1347000001-1347000960`; native
`1347010001-1347010060`; transfer games `1347020001-1347020040`; transfer
worlds `1347021001-1347022440`; bootstrap `1347025001`.
