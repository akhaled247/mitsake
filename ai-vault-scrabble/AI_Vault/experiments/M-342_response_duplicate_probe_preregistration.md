# M-342 preregistration: exact response-state duplication probe

## Question and hypothesis

M-341 found repeated own response generation is the dominant inner-trial cost. Do the same exact response state `(board, rack counts, cross masks)` recur across candidate-trial simulations often enough to justify a per-decision exact memo table?

H342a: at least 10% of own-response generator calls are exact duplicate states on at least12/20 positions, with the duplicated-call time estimate at least10% of total call time on at least12/20. If not, reject exact memoization as the next optimization and prototype a best-first bound approach.

## Treatment and baseline

Add a separate opt-in diagnostic flag that records exact response keys in a per-decision HashSet. Key is the full board byte array, full 27-count rack, and complete cross-mask vector. Count queries, unique keys, duplicates, and cumulative time for the duplicate calls as the avoided-work proxy. No generated result is cached or reused in this probe. Profiling and cache-probe flags default false.

Use M-335's 20 local states, 12 candidates, 8 trials per candidate, 60s cap, one warm-up and two measured calls per state. Compare probe off/on interleaved in the same process, resetting RNG. Preserve M-341 response timing and exact action/work parity.

## Gates

Quality requires 20/20 complete, no cap hits, exact actions and work parity off/on, finite counters, and paired median full-call overhead <=10% for the probe. A failed quality gate invalidates duplication-rate claims.

Support H342a only if both repeat-frequency and estimated-time criteria hold on at least12/20 positions. Falsify if duplicates are <2% on at least16/20 or estimated avoided time is <2% on at least16/20. Otherwise classify mixed. The avoided-time estimate is an upper bound because duplicate lookup/ownership and memory costs are not subtracted.

Five-minute wall cap. Diagnostic only, no strength claim or competitive seed usage, no production defaults changed. Registered 2026-11-07 before implementation/results.
