# M-423 results: skip duplicate root generation after exact search

## Disposition

**Timing and fallback gates passed on the registered diagnostic cohort.** All nine decisions returned legal moves in 5,781?5,799ms, below the 6,250ms ceiling. Exact search used 5.749s; all nine calls timed out as labeled and returned the fallback. The exact branch reported zero Python root generations, confirming removal of the redundant post-solver pass. M417 test remained closed.

## Critical unresolved anomaly

On all three positions, the fallback move's exact continuation utility was greater than the uncapped exact solver's reported root value (reported `oracle_score_diff` / fallback utility ranges: -38 / -24..-24; -38 / -20..-20; 40 / 151..151). These values imply negative ?regret,? which is impossible if the uncapped root solver and child continuation evaluate the same state, perspective, legal action set, and objective. The diagnostic runner did not gate on nonnegative regret, so its timing result is usable but the oracle comparison is not. Do not interpret fallback regret or treat the uncapped solver as a valid oracle until this discrepancy is resolved.

This is a correctness anomaly in the evaluation path or exact solver, not evidence that the fallback is stronger. The benchmark's exact oracle requires adversarial validation.

## Interpretation

The narrow optimization removes roughly 1.8s of post-solver Python root generation from the diagnostic call; measured decisions now fit the registered wall ceiling with about 200ms headroom. No completed bounded solve occurred, so complete-result parity was not observed. This is compute-containment evidence on three reused positions only, with no strength claim and no promotion.

## Follow-up

M-424 preregisters a direct parent/child minimax consistency audit. For one M417 training/validation state, independently validate root action legality, root player identity, terminal scoring, and the equality/inequality between uncapped root value and exact child values for returned actions. Do not use this solver as an oracle for fallback regret or broader strength evaluation until the audit passes.


## Correction after M-428/M-429 (2026-11-11)

The earlier child comparison used `solve_exact(child, root_player=original_player)` even though the opponent was to move. The root solver's action-selection loop maximizes at its root, so this call maximized for the wrong player. It was not a valid minimax continuation. Solving from `child.turn` and negating when needed yields fallback child utilities ?58, ?47, and 40 on the three states, against root values ?38, ?38, and 40. Correct regrets are 20, 9, and 0, all nonnegative. The apparent minimax counterexample is withdrawn. M-428/M-429 records supersede the prior interpretation; raw historical outputs remain for provenance.
