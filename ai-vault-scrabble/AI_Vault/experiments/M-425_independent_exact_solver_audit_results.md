# M-425 results: independent exact solver audit

## Disposition

**The counterexample reproduces in both implementations.** On the same canonical state, Python and Rust uncapped solvers both return root value ?38 and the same immediate-out move. Both child solvers return ?24 for the legal M423 fallback move. The Python root solve took 7.77s / 3,088 nodes; Rust took 10.79s / 172,087 nodes. Both evaluate the selected immediate-out move as ?38.

The frozen rerun followed SHA256 verification. An earlier run happened before a valid freeze because of an invocation/path error; it is excluded. M417 test remained closed.

## Interpretation

This rules out a Rust-only binding or output-conversion mistake. The discrepancy is shared by both exact implementations or by a shared state/rules/transition convention. It does not establish which implementation is correct. The Python solver is not a valid independent oracle here; it reproduces the same parent/child inconsistency. Both exact solvers are disqualified from strength and regret claims pending a root-action audit.

## Next

M426 will instrument whether the fallback action appears in the complete native root action list, whether native `apply_action` accepts it, and what the root loop computes for that specific child under the shared transposition table versus a fresh full-window solve. No solver changes until the failure is localized.


## Correction after M-428/M-429 (2026-11-11)

The earlier child comparison used `solve_exact(child, root_player=original_player)` even though the opponent was to move. The root solver's action-selection loop maximizes at its root, so this call maximized for the wrong player. It was not a valid minimax continuation. Solving from `child.turn` and negating when needed yields fallback child utilities ?58, ?47, and 40 on the three states, against root values ?38, ?38, and 40. Correct regrets are 20, 9, and 0, all nonnegative. The apparent minimax counterexample is withdrawn. M-428/M-429 records supersede the prior interpretation; raw historical outputs remain for provenance.
