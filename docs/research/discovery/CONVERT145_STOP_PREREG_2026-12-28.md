# CONVERT-145 two-decision fishing stopping policy: preregistration

**Tree node:** CONVERT-145 (parent A145), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-145 outcomes.

## Mechanism (frozen)

Over the actor's next two turns after the root action, policies differ only at
the first of those turns ("decision 1"): break = static-equity play;
refish = best-equity legal one-tile play if one exists in the top-six support
with equity within 5.0 of the best support equity, else static play; stopping
uses the refish move exactly under that near-best condition, else breaks.
Decision 2 is always the static-equity play. Net fishing return over the
horizon (root reply, decision 1, reply, decision 2) is actor scores minus
opponent scores on intervening replies, including failed refish attempts.

Roots are the first turn in a fresh static-equity game with `bag>=20`, rack
size 7, at least two guard-feasible top-six support plays (score >= static
rank-one support score), and at least one eligible one-tile play; 60 roots
`1345225001-1345226200` (first 60 valid in seed order). Candidate value
replaces only the leave component:
`static_equity(a) + E[net_return_stopping(a)]` over 12 common selection
worlds `1345231001 + root_index*12 + w`. Always-break and always-refish
policies on the same worlds are the fixed comparators. Frozen control is the
guard-feasible static-equity top under static continuation. Native champion
seeds `1345250001-1345250060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1345230001-1345230120`
with `history>=2`, `bag>=20`, rack size 7, whose current support contains a
legal one-tile play (cap two per game; amended before any policy outcome:
requiring the previous own move to have spent exactly one tile yielded only
2 snapshots in 120 games, since static play rarely spends one tile; world seeds
`1345232001 + (game_seed-1345230001)*24 + ordinal*12 + w`). Target is realized
net return over the next two own turns under the actual static game
(actor scores minus intervening opponent scores). The mechanistic predictor
is the mean stopping-policy net return over 12 public worlds. The comparator
is the always-break policy mean on the same worlds. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Disjoint evaluation worlds 16/root `1345240001 + root_index*16 + w`. Evaluate
each label under its own follow policy for the two decision turns, then static
continuation to settlement: candidate (stopping), always-refish comparator
action choice with refish follow, static control (static-equity top, static
follow), and native (static follow). Report terminal spread/MP and net
fishing returns per policy.

Gates: candidate net fishing return at least **2.0 points above both** the
always-refish and always-break returns of the same root actions (evaluated
per root action under each follow policy, then averaged); transfer F
**>1.0**; retained A145 gates: candidate spread > static control and > native
in mean, paired candidate-minus-native spread bootstrap 95% CI lower >0
(seed `1345260001`, 20,000 resamples), candidate MP > native, and all 60 roots
complete. Report returns by policy, spreads/MP, leave bands, switches, and
timing. If all gates pass add a default-off opt-in SearchAgent option with
parity/clean matched-clock tests; otherwise close without integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1345224522-1345262282`): roots `1345225001-1345226200`; transfer games
`1345230001-1345230120`; selection `1345231001-1345231720`; transfer worlds
`1345232001-1345233440`; evaluation `1345240001-1345240960`; native
`1345250001-1345250060`; bootstrap `1345260001`.
