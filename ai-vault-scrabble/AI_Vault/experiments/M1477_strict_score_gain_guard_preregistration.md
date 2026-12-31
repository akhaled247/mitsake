# M1477: strict score-gain guard diagnostic (development, no official seeds)

## Question and hypothesis

The production score-sacrifice guard rejects a depth-1 rollout override when
its immediate score is lower than the static-equity top play's score. It still
allows an override with equal immediate score but lower static equity (lower
retained leave), even though M1464 found that four-trial action choices are
noisy in losses. M1477 tests a **strict score-gain guard**: a non-top roll-out
override is kept only when its immediate score is strictly greater than the
static-equity top play's score; equal-score, lower-equity overrides fall back
to the static-equity top.

The hypothesis is that equal-score static-equity sacrifices are mostly
Monte Carlo noise and that rejecting them improves held-out continuation
value over the current guard. This is a development diagnostic only: no
official seed reservation, no engine/default change, and no strength claim.

## Frozen development cohort and arms

Use 40 fresh local Greedy-prefix public views (seeds `914798101-914798200`;
advance each seed through three GreedyAgent plies and retain the first public
acting view; skip games that end earlier, with no replacement of a selected
view). Only public board/rack/unseen/score/player/lexicon fields are used; no
game outcome or hidden rack/bag order is read.

For each view, recompute the native equity-six root support and evaluate
eight independent choice replicates with a deterministic seed derived from the
view rank and replicate. Each replicate runs two native depth-1 searches
(`candidates=6`, `trials=4`, equity pool, max_score reply, legacy utility,
2,000 ms total decision deadline, 20 ms reserve, cooperative movegen deadline):
one with the current guard enabled and one with raw search (guard disabled)
used to derive the strict-guard action by rejecting any non-top override whose
immediate score is <= the static-equity top score. Verify the current guard's
native action equals the raw-derived current-guard action; all selected moves
must belong to the legal six-root support and be legal on a witness game copy.

Evaluate all six roots on 32 independent shared sampled opponent-rack worlds
using the existing `native_diagnostic_depth2_trial_value` reference oracle
with the same world seed per view. For each choice pair, the paired reference
delta is strict-guard value minus current-guard value on those 32 worlds;
aggregate by averaging within view/replicate/world and bootstrap over the 40
views (20,000 resamples, seed `14770123`).

## Gate and disposition (development only)

Advance to a separately preregistered official strict-guard panel only if all
40 views and eight repeats complete, every current/strict action is legal and
in the six-root support, paired search work is exactly 24 completed trials per
decision, maximum decision wall is <=2,050 ms, strict guard changes at least
20/320 decisions, and mean held-out reference delta is positive with
cluster-bootstrap 95% CI lower bound >0. Otherwise close this strict-guard
candidate on these local views without retuning or reserving official seeds.
No production code or default change occurs in M1477.
