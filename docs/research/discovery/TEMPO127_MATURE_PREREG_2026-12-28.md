# TEMPO-127 two-turn setup maturation pricing: preregistration

**Tree node:** TEMPO-127 (parent A127), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before TEMPO-127 outcomes.

## Mechanism (frozen)

A setup matures when both of the actor's next two own turns occur with live
access (the static move on each is a play scoring >0); otherwise the
investment is expired (game ends first, or a pass/exchange means no live
access). Matured payoff is next-two-turn actor points if matured, else 0.
Trigger roots are the first turn in a fresh static-equity game with
`8<=bag<=25` and at least two guard-feasible top-six support plays (score >=
static rank-one support score) whose kept sizes include both >=3 (setup stem)
and <=2. 60 roots `1315891001-1315892200` (first 60 valid in seed order).

Candidate value replaces only the leave component:
`static_equity(a) + E[matured_setup_payoff(a)]` over 12 common selection
worlds `1315896001 + root_index*12 + w` followed under static-equity
continuation. The certain-value comparator uses the same worlds without
maturation weighting: `static_equity(a) + E[next2_points(a)]`. Frozen control
is the guard-feasible static-equity top. Native champion seeds
`1315910001-1315910060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1315895001-1315895040` with
`8<=bag<=25`, `history>=2` (cap three per game; world seeds
`1315897001 + (game_seed-1315895001)*36 + ordinal*12 + w`). Target is realized
matured payoff over the next two own turns after the snapshot turn (0 if the
game ends first or a turn lacks live access). The mechanistic predictor is the
mean matured payoff over 12 public worlds. The certain-value comparator is
`2 * actor_mean_score_per_turn` from pre-snapshot history (both turns valued
as certain at the historical mean). Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Disjoint evaluation worlds 16/root `1315900001 + root_index*16 + w`. Evaluate
candidate, certain-value comparator, static control, and native on every
world: terminal spread/MP, expired rate, matured payoff, and unweighted
next-two-turn points.

Gates: candidate expired rate at least **15% lower** than static control;
candidate unweighted next-two-turn points not lower than static control;
transfer F **>1.0**; retained A127 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1315920001`, 20,000 resamples), and all 60 roots complete.
Report expiry/maturation, setup points, spreads/MP, leave bands, switches,
bag at root, and timing. If all gates pass add a default-off opt-in
SearchAgent option with parity/clean matched-clock tests; otherwise close
without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1315890731-1315931940`): roots `1315891001-1315892200`; transfer games
`1315895001-1315895040`; selection `1315896001-1315896720`; transfer worlds
`1315897001-1315898440`; evaluation `1315900001-1315900960`; native
`1315910001-1315910060`; bootstrap `1315920001`.
