# CONVERT-146 natural-only bingo conversion pricing: preregistration

**Tree node:** CONVERT-146 (parent A146), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-146 outcomes.

## Mechanism (frozen)

A blankless conversion is a static bingo (7 placements, none blank) on either
of the actor's next two own turns. Roots are the first turn in a fresh
static-equity game with `bag>=20`, rack size 7, a legal bingo now, at least
two guard-feasible top-six support plays (score >= static rank-one support
score), and eligible kept blank counts spanning both values present in the
rack (wildcard dependence differs); 60 roots (first 60 valid in seed order).
Validity amendment before any policy outcome: the original root band
`1382981001-1382982200` yielded only 37 valid roots, so root scanning was
extended into the adjacent collision-free band `1382982201-1382985000`,
giving roots `1382981001-1382985000` (first 60 valid). Transfer, selection,
evaluation, and native seed bands are unchanged.

For every guard-feasible action `a`, follow the opponent reply and next two
own turns in 12 common public worlds. Natural conversion probability is the
conversion rate conditional on the actor's next-turn rack holding no blank
(0 if no such world). Candidate value replaces only the leave component:
`static_equity(a) + 20 * P_natural_convert(a)`. The undifferentiated-access
comparator credits any next-two-turn bingo access instead:
`static_equity(a) + 20 * P_any_bingo_next2(a)`. Frozen control is the
guard-feasible static-equity top. Native champion seeds
`1383000001-1383000060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1382985001-1382985120`
with `history>=2`, `bag>=20`, rack size 7, and a legal bingo now (cap two per
game; world seeds
`1382987001 + (game_seed-1382985001)*24 + ordinal*12 + w`). Target is realized
blankless conversion over the next two own turns. The mechanistic predictor
is the unconditional world conversion fraction. The binary-access comparator
is 0.30 if a blankless bingo is legally available at the snapshot, else 0.05
(frozen constants, ignoring blank allocation). Transfer F =
`MSE(comparator) / MSE(mechanistic)` (multiclass-free binary Brier). If
F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1382986001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1382990001 + root_index*16 + w`. Evaluate candidate, access
comparator, static control, and native on every world: terminal spread/MP,
blankless conversion, conditional natural conversion (pooled over
no-blank-next-rack worlds), and any-bingo access.

Gates: candidate pooled conditional natural conversion at least **10% higher**
than static control (matched nonblank simulations, pooled counts over all
roots/worlds) with candidate unconditional conversion not lower than control;
transfer F **>1.0**; retained A146 gates: candidate spread > static control
and > native in mean, paired candidate-minus-native spread bootstrap 95% CI
lower >0 (seed `1383010001`, 20,000 resamples), and all 60 roots complete.
Report conversions/access, spreads/MP, leave bands, switches, and timing. If
all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1382979930-1383017390`): roots `1382981001-1382985000`; transfer games
`1382985001-1382985120`; selection `1382986001-1382986720`; transfer worlds
`1382987001-1382988440`; evaluation `1382990001-1382990960`; native
`1383000001-1383000060`; bootstrap `1383010001`.
