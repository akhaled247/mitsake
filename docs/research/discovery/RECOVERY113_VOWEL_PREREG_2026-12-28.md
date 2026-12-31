# RECOVERY-113 sustained vowel-shortage pricing: preregistration

**Tree node:** RECOVERY-113 (parent A113), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-113 outcomes (root-validity scan only sized the band:
62/3000 triggers in `1313670001-1313673000`).

## Mechanism (frozen)

Vowels are nonblank `A,E,I,O,U`. Trigger roots are a fixed board cohort:
static-equity prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent
rack >0, consonant-heavy initial rack (vowel count <=1, consonant count >=5),
at least two guard-feasible top-six support plays (score >= static rank-one
support score) whose kept vowel counts include both 0 and >=1. Initial rack
leave-value bands `<0`, `[0,15)`, `>=15` and unseen vowel share are recorded
descriptively; no unseen-share threshold is imposed (early unseen vowel share
is ~0.40).

After a root action, follow the next three own turns in common public worlds
under static-equity continuation for both seats (intervening replies and
misses included; worlds shuffle the public unseen multiset, weighting draws
by tile multiplicity, including the exact probability of vowel-free refills).
A turn is vowel-free when the actor rack at turn start has zero nonblank
vowels; it is a vowel-free low turn when additionally the static move is a
pass/exchange or scores <15. The primary trajectory metric
`consecutive_vowel_free_low` is the initial run of vowel-free low turns over
those three own turns. Also record total vowel-free low turns, vowel-free
turns, and forced turns (vowel-free pass/exchange).

Transfer games first measure forced-dump loss: over every vowel-free own turn
in 40 fresh static games, loss is `15 - score` for a play scoring <15, `15`
for pass/exchange, and 0 for a play scoring >=15; the penalty coefficient
`lambda` is that mean clipped to `[5,15]`. Candidate value replaces only the
leave component: `static_equity(a) - lambda * E[consecutive_vowel_free_low(a)]`
over 12 selection worlds. Frozen control is the guard-feasible static-equity
top. Static-penalty comparator:
`static_equity(a) - lambda * (1 if kept_vowel_count(a)==0 else 0)`. Native
champion seeds `1313700001-1313700060` are also compared.

## Transfer prediction

Snapshots are own turns in the same 40 transfer games with vowel count 0,
`history>=2`, `bag>=8`, and a current plus two future own turns in the actual
game (cap three per game; world seeds
`1313711001 + (game_seed-1313710001)*36 + ordinal*12 + w`). Realized target is
the consecutive vowel-free-low run over those three actual own turns. The
mechanistic predictor is the mean run over 12 public worlds; the static
predictor is 3.0 (vowel-free now persists). Transfer F =
`MSE(static) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

60 fresh roots `1313670001-1313676000` (first 60 valid in seed order);
selection worlds 12/root `1313680001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1313690001 + root_index*16 + w`. Evaluate candidate, static
control, static-penalty control, and native on every world: terminal
spread/MP under static continuation plus the vowel trajectory metrics above.

Gates: candidate `consecutive_vowel_free_low` at least **10% lower** than the
frozen static-equity control; transfer F **>1.0**; candidate consecutive
metric not greater than the static-penalty control; retained A113 gates:
candidate vowel-free turns not greater than static control, candidate forced
(vowel-free pass/exchange) turns fewer than static control, candidate spread
> static control and > native in mean, paired candidate-minus-native spread
bootstrap 95% CI lower >0 (seed `1313720001`, 20,000 resamples), and all 60
roots complete. Report `lambda`, spreads/MP, vowel metrics, leave bands,
initial vowel counts, switches, and timing. If all gates pass add a
default-off opt-in SearchAgent option with parity/clean matched-clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1313668468-1313725000`): roots `1313670001-1313676000`; selection
`1313680001-1313680720`; evaluation `1313690001-1313690960`; native
`1313700001-1313700060`; transfer games `1313710001-1313710040`; transfer
worlds `1313711001-1313712440`; bootstrap `1313720001`.
