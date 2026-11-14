# M-427 results: root-loop value for the fallback action

## Finding

The target fallback appears at root action index 887 and applies successfully. The root search reaches it with alpha ?38 and beta 1,000,000,000; there is no transposition entry for the immediate child state. Its search returns ?57, leaving root best at ?38. A fresh full-window solve of the same child returns ?24 (928 nodes). The root result remains ?38 and selects the immediate-out play.

This localizes the discrepancy below the target action's top-level TT lookup: the narrowed-window subtree search returns a value/bound inconsistent with the full-window child result. It points to alpha-beta search or descendant transposition-bound handling, but does not yet distinguish them. The standard solver result and node count match previous runs.

## Protocol note

The first probe launch ran before freeze due a working-directory mistake and is excluded. The unchanged probe was then frozen, all input hashes verified, and rerun; the values reproduced. Focused bounded Rust tests passed 3/3 before probe execution. No solver behavior was changed and M417 test remained closed.

## Next

M428 will run the same child with a fresh transposition table under the inherited alpha window and compare it with the shared-table root result and full-window child value. If the fresh narrow-window result is also ?57, investigate alpha-beta fail-soft/cutoff logic; if it differs, investigate cross-sibling TT bound reuse.


## Correction after M-428/M-429 (2026-11-11)

The earlier child comparison used `solve_exact(child, root_player=original_player)` even though the opponent was to move. The root solver's action-selection loop maximizes at its root, so this call maximized for the wrong player. It was not a valid minimax continuation. Solving from `child.turn` and negating when needed yields fallback child utilities ?58, ?47, and 40 on the three states, against root values ?38, ?38, and 40. Correct regrets are 20, 9, and 0, all nonnegative. The apparent minimax counterexample is withdrawn. M-428/M-429 records supersede the prior interpretation; raw historical outputs remain for provenance.
