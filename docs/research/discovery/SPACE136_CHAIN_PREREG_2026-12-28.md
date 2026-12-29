# SPACE-136 two-stage multiplier chain pricing: preregistration

**Tree node:** SPACE-136 (parent A136), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-136 outcomes.

## Mechanism (frozen)

A stage-1 play covers a letter-premium square (DL/TL); its placement cells
create routes. A later play in the four-ply window is linked when it covers a
word-premium square (DW/TW) orthogonally adjacent to an earlier stage-1
placement cell (either seat's stage 1 enables either seat's stage 2; the
cashier earns the linked points). Net linked points are actor linked points
minus opponent linked points over root + reply + next actor + next opponent
plies. Trigger roots are a fixed board cohort: static-equity prefixes plies
cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at least one eligible
top-six play covering a letter premium and one eligible play covering none
(score >= static rank-one support score for eligibility throughout). Initial
leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

Candidate value replaces only the leave component:
`static_equity(a) + E[net_linked(a)]` over 12 common selection worlds
`1325566001 + root_index*12 + w` under static-equity continuation. The
additive comparator credits actor premium-covering plays directly:
`static_equity(a) + E[actor_premium_points_4ply(a)]`. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1325580001-1325580060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1325565001-1325565040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1325567001 + (game_seed-1325565001)*36 + ordinal*12 + w`). Target is realized
net linked points over the next four plies from the snapshot in the actual
game. The mechanistic predictor is the mean over 12 public worlds. The
additive comparator is the snapshot static move's score if it covers any
premium square, else 0 (immediate square values only, ignoring the chain).
Transfer F = `MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail
without policy.

## Holdout screen

60 fresh roots `1325563001-1325564200` (first 60 valid in seed order);
disjoint evaluation worlds 16/root `1325570001 + root_index*16 + w`. Evaluate
candidate, additive comparator, static control, and native on every world:
terminal spread/MP, net linked points, and actor linked points over four
plies.

Gates: candidate minus static-control net linked points at least **+1.0 over
four plies**; transfer F **>1.0**; retained A136 gates: candidate net linked
points higher than static control (implied by the +1 gate), candidate spread
> static control and > native in mean, paired candidate-minus-native spread
bootstrap 95% CI lower >0 (seed `1325585001`, 20,000 resamples), and all 60
roots complete. Report linked points by seat, spreads/MP, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1325562078-1325588962`): roots `1325563001-1325564200`; transfer games
`1325565001-1325565040`; selection `1325566001-1325566720`; transfer worlds
`1325567001-1325568440`; evaluation `1325570001-1325570960`; native
`1325580001-1325580060`; bootstrap `1325585001`.
