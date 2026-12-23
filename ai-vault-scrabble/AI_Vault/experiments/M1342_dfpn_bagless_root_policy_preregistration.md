# M1342 preregistration — DFPN bagless outcome policy

## Hypothesis and route

M1340 found a positive but inconclusive W/D/L signal for threshold-8 completed-root preservation; only 12/24 candidate exact-score searches completed at a mean 1.39 s decision time. M1341's last-bag immediate rack-out alternative failed its mechanism gate. M1342 tests a materially different proof-directed search architecture: depth-first proof-number search (DFPN) for exact win/draw/loss at bag-empty root states. Unlike alpha-beta, DFPN schedules the most proving/disproving child of the binary threshold proposition. It may complete useful outcome decisions within the existing clock more often. No heuristic child pruning is allowed.

## Fresh public root cohort

Generate native max-score self-play with seeds 13420001–13420128 using local NWL23. Take the first player-0 public state per seed with empty bag and 7–8 total rack tiles. Select the first 24 eligible seeds in ascending order; require at least 20 for value analysis. This is a new development cohort, independent of M1332/M1336/M1337/M1340. Selection uses only public eligibility; no outcome, exact proof, or candidate action filters. For implementation smoke, scan separate development seeds 13420999–13421030 and use the first seed producing an eligible root; exclude the entire smoke block from the main cohort.

## Policies and budget

- Champion: current Rust SearchAgent with 6×4 depth-one rollout, exact threshold 6, current score guard, 2,000 ms decision ceiling and 20 ms reserve.
- DFPN candidate: call the new native W/D/L root solver on the same public reconstructed bag-empty state, threshold 8, 1,980 ms wall budget and 100,000-node hard ceiling, which also bounds transposition-table growth. A completed win/draw returns the proven action. A completed all-losing proof or any incomplete proof preserves the champion action. No champion default changes.

Record category proof completion, action change, nodes, expanded states, generated actions, TT entries, native time, and full decision wall. Verify legal fallback on timeout and exact tiny-state parity with exhaustive and existing alpha-beta outcome solvers.

## Terminal certificates and uncertainty

For changed actions, prove each arm's fixed-action terminal W/D/L with the existing null-window `prove_endgame_outcome_bounded`, 10,000 ms per distinct action. Immediate terminal actions are scored directly. Identical actions have exact paired delta zero. Each completed proof maps to match points 1/.5/0. Each timeout stays [0,1]; candidate-minus-champion bounds are [candidate.lower−champion.upper, candidate.upper−champion.lower]. Keep all selected roots and unresolved pairs in the denominator.

Bootstrap lower per-root delta bounds and upper per-root delta bounds separately over independent seed roots, 20,000 resamples, seed 13420101. Report the conservative 95% interval as the 2.5th percentile of lower-bound means through the 97.5th percentile of upper-bound means. No timeout is imputed or discarded.

Advance only with at least 20 roots, at least 4 changed actions, at least one strictly proven positive transition, and conservative lower interval endpoint above zero, with no proven win/draw downgrade. Otherwise close as no strength inference. A pass only earns a new prospectively registered fair-clock Macondo panel.

## Validation and integrity

Exhaustive tiny-tree W/D/L parity and zero-budget legal fallback are mandatory for this implementation. Freeze runner, preregistration, native/Python source, release extension, and NWL23 asset before execution. Persist only action hashes and numeric state/proof records; no rack, board, word, or move identities. Development seeds are not match seeds. Do not open M1337 values or change any earlier gate.
