# SPACE-137 parallel-run simultaneous-cross pricing: preregistration

**Tree node:** SPACE-137 (parent A137), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-137 outcomes.

## Mechanism (frozen)

Cross score of a play is the sum of its perpendicular word scores (words of
length >=2 perpendicular to the main direction, premiums applied to newly
placed tiles). A parallel play forms at least two such cross words; its cross
points are that sum. Trigger roots are a fixed board cohort: static-equity
prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, root
feasible parallel cross score >=10 (maximum cross points over legal parallel
plays for the root rack), and at least two guard-feasible top-six support
plays (score >= static rank-one support score). Initial leave-value bands
`<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow four plies (root, reply, next
actor, next opponent) in 12 common public worlds under static-equity
continuation. Net cross points are actor parallel-cross points minus opponent
parallel-cross points over those plies. Candidate value replaces only the
leave component: `static_equity(a) + E[net_cross(a)]`. The independent
comparator credits actor parallel-cross points alone:
`static_equity(a) + E[actor_cross_4ply(a)]`. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1323630001-1323630060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1323615001-1323615040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1323617001 + (game_seed-1323615001)*36 + ordinal*12 + w`). Target is net
parallel-cross points over the next four plies from the snapshot in the actual
game. The mechanistic predictor is the mean over 12 public worlds. The
persistent comparator is the snapshot feasible parallel cross score (maximum
cross points over legal parallel plays for the snapshot rack, ignoring the
reply transition). Transfer F = `MSE(comparator) / MSE(mechanistic)`. If
F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1323610001-1323611200` (first 60 valid in seed order);
selection worlds 12/root `1323616001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1323620001 + root_index*16 + w`. Evaluate candidate,
independent comparator, static control, and native on every world: terminal
spread/MP, net parallel-cross points, and actor parallel-cross points over
four plies.

Gates: candidate minus static-control net cross points at least **+1.0 within
two rounds**; transfer F **>1.0**; retained A137 gates: candidate spread >
static control and > native in mean, paired candidate-minus-native spread
bootstrap 95% CI lower >0 (seed `1323633001`, 20,000 resamples), candidate MP
> native, and all 60 roots complete. Report cross points, spreads/MP, leave
bands, switches, and timing. If all gates pass add a default-off opt-in
SearchAgent option with parity/clean matched-clock tests; otherwise close
without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1323609828-1323635030`): roots `1323610001-1323611200`; transfer games
`1323615001-1323615040`; selection `1323616001-1323616720`; transfer worlds
`1323617001-1323618440`; evaluation `1323620001-1323620960`; native
`1323630001-1323630060`; bootstrap `1323633001`.
