# RECOVERY-115 leave expiry at partner exhaustion: preregistration

**Tree node:** RECOVERY-115 (parent A115), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-115 outcomes.

## Mechanism (frozen)

Two need classes for a retained fragment (natural tiles; blank counts as
S/blank partner, never as vowel/consonant):

- `need_vowel`: vowels <=1 and consonants >=3 (consonant fragment seeks a
  vowel complement).
- `need_sblank`: S+blank <=1 and vowels >=3 (vowel fragment seeks an S/blank
  complement).

They are mutually exclusive. Trigger roots are a fixed board cohort:
static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent
rack >0, initial rack has a need class, at least two guard-feasible top-six
support plays (score >= static rank-one support score), and eligible kept
racks include both a need state and a no-need state. Root supply for the
initial need class is its unseen share (`vowels/total_unseen` or
`(S+blank)/total_unseen`); initial leave-value bands `<0`, `[0,15)`, `>=15`
are recorded descriptively.

For every guard-feasible support action `a`, follow the next three own turns
in 12 common public worlds under static-equity continuation for both seats
(intervening replies and misses included; worlds shuffle the public unseen
multiset, weighting partner draws by multiplicity). If the kept rack has need
class `c`, `uncompleted_need_turns(a)` counts those own turns whose rack still
has need `c` (no productive complement arrived and the fragment has not been
spent); if the kept rack has no need it is 0. Candidate value replaces only
the leave component: `static_equity(a) - 3.0 * E[uncompleted_need_turns(a)]`.
Frozen control is the guard-feasible static-equity top. Timeless comparator:
`static_equity(a) - 3.0 * (1 if kept rack has a need else 0)`. Native champion
seeds `1321870001-1321870080` are also compared.

## Transfer prediction

Snapshots are own turns in 40 fresh static games `1321842001-1321842040` whose
rack has a need class, with `history>=2`, `bag>=8`, and a current plus two
future own turns in the actual game (cap three per game; world seeds
`1321843001 + (game_seed-1321842001)*36 + ordinal*12 + w`). Realized target is
the number of those three actual own turns still in the snapshot need class.
The mechanistic predictor is the mean over 12 public worlds; the timeless
static predictor is 3.0 (need persists). Transfer F =
`MSE(static) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

80 fresh roots `1321840001-1321841200` (first 80 valid in seed order);
selection worlds 12/root `1321850001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1321860001 + root_index*16 + w`. Evaluate every support action
by terminal spread under static continuation (16 worlds) for top-choice
regret `best support spread - selected spread`, plus trajectory
uncompleted-need metrics for candidate/control/timeless/native. Supply strata
are assigned covariate-only: within each initial need class, roots below that
class's median root supply are low-supply, the rest high-supply.

Gates: transfer F **>1.0**; low-supply candidate mean regret at least **5%
lower** than static control; high-supply candidate mean regret **not greater**
than static control (no reversal); retained A115 gates: overall candidate
mean regret lower than static control, candidate spread > native in mean,
paired candidate-minus-native spread bootstrap 95% CI lower >0 (seed
`1321845001`, 20,000 resamples), and all 80 roots complete. Report regret by
stratum/class, spreads/MP, uncompleted-need means, leave bands, switches, and
timing. If all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1321838960-1321870586`): roots `1321840001-1321841200`; transfer games
`1321842001-1321842040`; transfer worlds `1321843001-1321844440`; bootstrap
`1321845001`; selection `1321850001-1321850960`; evaluation
`1321860001-1321861280`; native `1321870001-1321870080`.
