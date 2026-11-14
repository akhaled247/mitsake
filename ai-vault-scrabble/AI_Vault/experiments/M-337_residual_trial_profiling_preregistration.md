# M-337 preregistration: residual trial-phase profiling

## Question and hypothesis

M-335 found 99.76% median call-time residual after root movegen/ranking. M-336 showed fixed `trials=8` with no cap is repeatable. What portion of each legal depth-2 trial is spent choosing/generating the opponent response?

H337a: opponent response generation/evaluation accounts for at least 60% of time inside `depth2_trial_value` on at least 16 of 20 local states. This would prioritize reply-generation optimization; failure routes to rack sampling, board transition, or aggregation instrumentation.

## Treatment and baseline

Instrument two nested, non-overlapping intervals in Rust: total `depth2_trial_value` body time and time spent selecting/generating the opponent reply (including the existing optional counter-search reply routine when enabled). Their difference is the remainder of the trial body. Also retain M-335 movegen/ranking stage values and the full-call bridge timer. Instrumentation is opt-in via an explicit diagnostic flag, false by default. It may not change branching, RNG calls, ordering, scores, or cap checks.

Baseline is the already archived M-336 uninstrumented-at-trial-level run on the same 20 states, 12 candidates, trials=8, cap=60,000ms. Run one warmup and two measured calls per state with the same reset RNG. Use same release build settings and local single-process execution.

## Gates

Primary: per-state median reply-generation time / per-state median `depth2_trial_value` time. Support H337a if ratio >=0.60 on at least16/20 states. Falsify if ratio <0.30 on at least10/20 states. Otherwise mixed.

Quality: all 20 states complete, per-state work counts equal across repeats, no cap hits, exact action equality with M-336 for the same RNG on every position, finite nonnegative timings, and reply time <= trial-body time plus 2ms. Runtime overhead gate: paired median full-call time increase versus M-336 <=10%; otherwise report stage shares as overhead-contaminated and reduce instrumentation.

## Budget and provenance

20 fresh local states from M-335/M-336, one warmup plus two measured repetitions, fixed work, no competitive games or seed-ledger entries, 5-minute wall cap. Local deterministic model-matched NWL23 states are reused only for this mechanism diagnostic, not strength validation.

## Falsification and limitations

A large reply fraction does not identify whether lexicon traversal, cross-mask preparation, move scoring, or reply evaluation is the hot subcomponent. It also does not establish strength benefit. If counter-search is off, results describe the ordinary greedy-reply path only. Overhead or parity failures invalidate the treatment measurement, not the search hypothesis.

Registered 2026-11-07 before implementation and results.
