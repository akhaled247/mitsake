# RECOVERY-112 joint duplicate clearance pricing: preregistration

**Tree node:** RECOVERY-112 (parent A112), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-112 outcomes.

## Mechanism (frozen)

Duplicate excess for a rack is `sum(max(0, count-1))` over natural letters
excluding `S`, `E`, and blank (the A112 definition). Trigger roots are a fixed
board cohort: static-equity prefixes plies cycling `(3,5,7,9,11,13)`,
`bag>=20`, opponent rack >0, initial rack duplicate excess >=1, and at least
two guard-feasible top-six support plays (score >= static rank-one support
score) whose kept-rack duplicate excess differs (`max-min >= 1`). Initial rack
leave value is recorded in bands `<0`, `[0,15)`, `>=15` (descriptive).

For every guard-feasible support action `a`, estimate retained
duplicate-turns over the next three own turns in 12 common public worlds
`1345870001 + root_index*12 + w`: apply `a`, then follow static-equity
continuation for both seats (intervening replies and misses included). At the
start of each own turn record current duplicate excess; the trajectory total is
`retained_dup_turns`. Worlds shuffle the public unseen multiset, so future
duplicate draws are weighted by physical-tile multiplicity. Joint-clear events
count own turns whose static play uses >=2 natural tiles of a letter that was
duplicated at turn start; sequential dumps use exactly 1.

Candidate value replaces only the leave component:
`static_equity(a) - 3.0 * E[retained_dup_turns(a)]`. Frozen control is the
guard-feasible static-equity top. A static-duplicate-penalty control
`static_equity(a) - 3.0 * kept_duplicate_excess(a)` is the named comparator.
Native champion seeds `1345890001-1345890060` are also compared.

## Transfer prediction

On 40 fresh static-equity games `1345900001-1345900040`, take snapshots at own
turns (`history>=2`, `bag>=8`, duplicate excess >=1) having a current and two
future own turns in the actual game; cap three snapshots per game (world seeds
`1345901001 + (game_seed-1345900001)*36 + snapshot_ordinal*12 + w`). Realized
target is the actual sum of duplicate excess over those three own turns. The
mechanistic predictor is the mean retained duplicate-turns over 12 public
worlds followed under static continuation; the static-penalty predictor is
`3.0 * current_duplicate_excess`. Transfer F is
`MSE(static penalty) / MSE(mechanistic)`. If F <= 1, close fail without the
policy stage.

## Holdout screen

60 fresh roots `1345864001-1345864800` (first 60 valid in seed order);
selection worlds above; disjoint evaluation worlds 16/root
`1345880001 + root_index*16 + w`. Evaluate candidate, static control,
static-penalty control, and native on every world: terminal spread/MP under
static continuation plus retained duplicate-turns, duplicate-turn count, and
joint/sequential events over the next three own turns.

Gates: candidate retained duplicate-turns at least **10% lower** than the
frozen static-equity control; transfer F **>1.0**; candidate retained
duplicate-turns not greater than the static-penalty control; retained A112
gates: candidate spread > static control and > native in mean, paired
candidate-minus-native spread bootstrap 95% CI lower >0 (seed `1345905001`,
20,000 resamples), and all 60 roots complete. Report spreads/MP, retained
metrics, joint/sequential events, leave bands, switches, and timing. If all
gates pass add a default-off opt-in SearchAgent option with parity/clean
matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1345863141-1345912135`): roots `1345864001-1345864800`; selection
`1345870001-1345870720`; evaluation `1345880001-1345880960`; native
`1345890001-1345890060`; transfer games `1345900001-1345900040`; transfer
worlds `1345901001-1345902440`; bootstrap `1345905001`.
