# SPACE-140 productive-hook renewal pricing: preregistration

**Tree node:** SPACE-140 (parent A140), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before SPACE-140 outcomes.

## Mechanism (frozen)

A productive hook for a rack/board is a distinct placement cell covered by at
least one legal play scoring >=15. Hook inventory is the count of such cells.
A scarce hook is covered by at most two plays scoring >=15. Trigger roots are
a fixed board cohort: static-equity prefixes plies cycling `(3,5,7,9,11,13)`,
`bag>=20`, opponent rack >0, at least one scarce productive hook, at least two
guard-feasible top-six support plays (score >= static rank-one support score),
and eligible plays include both a scarce-hook user and a non-user. Initial
leave-value bands `<0`, `[0,15)`, `>=15` are recorded descriptively.

For every guard-feasible action `a`, follow two rounds (root, reply, next
actor, next opponent, next actor) in 12 common public worlds under
static-equity continuation. Net renewal is
`((H1+H2)/2 - H0)` where H0/H1/H2 are actor productive-hook inventories at
the root and the next two actor turns. Candidate value replaces only the
leave component: `static_equity(a) + 0.5 * E[net_renewal(a)]`. Frozen control
is the guard-feasible static-equity top. Native champion seeds
`1322660001-1322660060` are compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1322645001-1322645040` with
`history>=2`, `bag>=20` (cap three per game; world seeds
`1322647001 + (game_seed-1322645001)*36 + ordinal*12 + w`). Target is actor
productive-hook inventory at the next own turn in the actual game (0 if
ended). The mechanistic predictor is the mean over 12 public worlds. The
current-inventory comparator is the snapshot hook inventory (persistent, no
birth/death transition). Gates: mechanistic MAE at least **5% lower** than the
comparator and transfer F (comparator/mechanistic MSE) **>1.0**. If either
fails, close fail without policy.

## Holdout screen

60 fresh roots `1322643001-1322644200` (first 60 valid in seed order);
selection worlds 12/root `1322646001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1322650001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP, hook inventories
H1/H2, and net renewal.

Retained A140 gates: candidate MP > native in mean with paired
candidate-minus-native MP bootstrap 95% CI lower >0 (seed `1322664001`,
20,000 resamples), and all 60 roots complete. Report hook inventories/
renewal, spreads/MP, leave bands, switches, and timing. If all gates pass add
a default-off opt-in SearchAgent option with parity/clean matched-clock
tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1322642359-1322666104`): roots `1322643001-1322644200`; transfer games
`1322645001-1322645040`; selection `1322646001-1322646720`; transfer worlds
`1322647001-1322648440`; evaluation `1322650001-1322650960`; native
`1322660001-1322660060`; bootstrap `1322664001`.
