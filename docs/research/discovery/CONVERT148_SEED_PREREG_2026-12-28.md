# CONVERT-148 surviving seeded eight-letter completions: preregistration

**Tree node:** CONVERT-148 (parent A148), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before CONVERT-148 outcomes.

## Mechanism (frozen)

A seeded completion survives rival interference when, after the candidate
action and the opponent's intervening reply, the actor's next turn offers a
legal play whose main word has length >= 8 and whose main-word run includes
at least one cell occupied by the candidate's placements (contiguous on the
post-reply board). Trigger roots are a fixed board cohort: static-equity
prefixes plies cycling `(3,5,7,9,11,13)`, `bag>=20`, opponent rack >0, at
least two guard-feasible top-six support plays (score >= static rank-one
support score), at least one eligible action forming >= 2 words, and at
least one eligible action placing a rack-unique letter (a scarce letter
placeable now); 60 roots `1385803101-1385805600` (first 60 valid in seed
order).

For every guard-feasible action `a`, follow the opponent static reply and
the actor's next turn in 12 common public worlds. Candidate value replaces
only the leave component: `static_equity(a) + 20 * P_seeded_completion(a)`.
The undifferentiated binary-access comparator credits any eight-letter
opportunity instead: `static_equity(a) + 20 * P_any_eight_next(a)`. Frozen
control is the guard-feasible static-equity top. Native champion seeds
`1385813001-1385813060` are compared. Initial leave-value bands `<0`,
`[0,15)`, `>=15` are recorded descriptively.

## Transfer prediction

Snapshots are own turns in 120 fresh static games `1385807001-1385807120`
with `history>=2`, `bag>=20`, rack size 7, at least two eligible support
plays, and at least one eligible action forming >= 2 words (cap two per
game; world seeds
`1385809001 + (game_seed-1385807001)*24 + ordinal*12 + w`). Target is the
realized seeded completion in the actual game (static move, opponent reply,
then the actor's next turn). The mechanistic predictor is the
candidate-chosen action's world seeded-completion fraction; the comparator
is the static-top action's fraction on the same worlds. Transfer F =
`MSE(comparator) / MSE(mechanistic)`. If F <= 1, close fail without policy.

## Holdout screen

Selection worlds 12/root `1385808001 + root_index*12 + w`; disjoint evaluation
worlds 16/root `1385811001 + root_index*16 + w`. Evaluate candidate, binary
comparator, static control, and native on every world: terminal spread/MP,
seeded completions, any-eight access, words formed by the chosen action, and
net points through the actor's next turn.

Gates: candidate seeded-completion rate at least **10% higher** than static
control (relative; if the control rate is 0, candidate must exceed it);
positive net payoff (candidate eval spread > static control in mean);
transfer F **>1.0**; retained A148 gates: candidate words formed >= control,
candidate spread > native in mean with paired candidate-minus-native spread
bootstrap 95% CI lower >0 (seed `1385814001`, 20,000 resamples); all 60 roots
complete. Report completions/access, words, spreads/MP, leave bands,
switches, and timing. If all gates pass add a default-off opt-in SearchAgent
option with parity/clean matched-clock tests; otherwise close without
integration.

Seed bands exact-boundary checked before prereg (collision-free gap
`1385803010-1385832418`): roots `1385803101-1385805600`; transfer games
`1385807001-1385807120`; selection `1385808001-1385808720`; transfer worlds
`1385809001-1385810440`; evaluation `1385811001-1385811960`; native
`1385813001-1385813060`; bootstrap `1385814001`.
