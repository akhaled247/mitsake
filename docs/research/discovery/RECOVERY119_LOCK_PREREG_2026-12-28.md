# RECOVERY-119 competitive-intersection lock pricing: preregistration

**Tree node:** RECOVERY-119 (parent A119), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-119 outcomes.

## Mechanism (frozen)

At any actor turn, competitive plays are frozen top-six support plays with
static equity within 5.0 points of the best support equity. The lock set is
the intersection of their retained multisets restricted to natural (nonblank)
letters; a turn is forced-retained when the lock set is nonempty (requiring at
least two competitive plays). Trigger roots are a fixed board cohort:
static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent
rack >0, lock set nonempty, at least two guard-feasible top-six support plays
(score >= static rank-one support score), and eligible plays include both a
lock-spending play (uses a lock letter) and a lock-retaining play (uses no
lock letter). Initial leave-value bands `<0`, `[0,15)`, `>=15` are recorded
descriptively.

For every guard-feasible support action `a`, follow the next two own turns in
12 common public worlds under static-equity continuation for both seats
(intervening replies included) and count forced-retained turns by propagating
the competitive-intersection lock at each own turn. Candidate value replaces
only the leave component: `static_equity(a) - 3.0 * E[forced_retained_turns(a)]`.
Frozen control is the guard-feasible static-equity top. Native champion seeds
`1311820001-1311820060` are also compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1311805001-1311805040` with
nonempty lock set, `history>=2`, `bag>=8`, and a current plus one future own
turn (cap three per game; world seeds
`1311806001 + (game_seed-1311805001)*36 + ordinal*12 + w`). Realized target is
forced-retained turns over those two actual own turns. The mechanistic
predictor is the mean over 12 public worlds. The single-tile-frequency
comparator is `2.0 * (max natural-letter count in rack / rack size)`. Transfer
F = `MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1311795001-1311796200` (first 60 valid in seed order);
selection worlds 12/root `1311800001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1311810001 + root_index*16 + w`. Evaluate candidate, static
control, and native on every world: terminal spread/MP and forced-retained
turns over the next two own turns.

Gates: candidate forced-retained turns at least **10% lower** than the frozen
static-equity control (nonblank locks); transfer F **>1.0**; retained A119
gates: candidate spread > static control and > native in mean, paired
candidate-minus-native spread bootstrap 95% CI lower >0 (seed `1311830001`,
20,000 resamples), and all 60 roots complete. Report retention, spreads/MP,
lock letters, leave bands, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1311794092-1311834297`): roots `1311795001-1311796200`; selection
`1311800001-1311800720`; transfer games `1311805001-1311805040`; transfer
worlds `1311806001-1311807440`; evaluation `1311810001-1311810960`; native
`1311820001-1311820060`; bootstrap `1311830001`.
