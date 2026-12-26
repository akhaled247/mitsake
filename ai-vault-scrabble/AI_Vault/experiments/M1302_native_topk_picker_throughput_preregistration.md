# M1302 opt-in single-move native top-K return: throughput screen

**Status:** prospective CPU-only development performance comparison. Not a strength or heuristic keep/revert panel.

## Arms and workload

Reference is M1185's exact policy: call native top-8 static equity, then use top-2 greedy or Python `Random.choices` over top-4/top-8 with exponents 0.90/1.15. Candidate requests only the needed top-k and returns the selected move from Rust, passing the same Python-generated cumulative weights and the exact `Random.random()` draw. Both use the same native binary, initial deals, policy styles and four process workers.

Use 96 matched local self-play seeds 13000025-13000120, split into four 24-seed rounds. Balance round order baseline/candidate, candidate/baseline, baseline/candidate, candidate/baseline. Require identical full action/score traces, terminal scores and end reasons across every paired game; no nonterminal cap. Measure end-to-end batch wall, games/hour, native-selection call wall, and memory-free compact output counts. No external match or competitive result is inferred.

## Decision

Retain this opt-in native selector only if every matched game is exactly identical and geometric mean end-to-end throughput improves by at least 10%, with no round showing a slowdown over 5%. Otherwise remove the selector implementation. A pass is a self-play throughput improvement only; it does not authorize champion/default changes.
