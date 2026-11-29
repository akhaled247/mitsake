# M862 amendment 02: report eliminated-subtree estimates safely

**Recorded:** 2026-11-22 after v02 focused tests failed and before any runner execution.

## Preserved result

Freeze v02 hashes matched. The focused suite returned 3 passed / 1 failed in 1.523 seconds. The deterministic reference case eliminated all leaves of some subtrees, after which the implementation attempted to compute a diagnostic `action_values` tuple only over the active set and raised `ValueError` on an empty subtree. The runner did not execute and no registered discovery or confirmation stream was touched. Preserve `children/M-862/tier1_test_stdout.txt`; this is an implementation failure, not an algorithm result.

## Repair and stream accounting

For the reported diagnostic values only, compute each root action's empirical minimum from all of that subtree's sampled leaves, including already-eliminated leaves. Continue returning the final survivor as the SR-MCTS recommendation; do not use the diagnostic tuple to affect eliminations or action selection. Add an explicit regression case in the independent reference test.

Retire the attempted but unused v02 runner labels `8620001-8620256` under the no-retry rule. Reserve fresh labels `86210001-86210128` for discovery and `86210129-86210256` for held-out confirmation. Keep T=2048, all distributions, gates, epsilon, bootstrap, and algorithms unchanged. Freeze revised source and hashes as v03 before any further tests. If v03 fails, archive without another repair or replay.
