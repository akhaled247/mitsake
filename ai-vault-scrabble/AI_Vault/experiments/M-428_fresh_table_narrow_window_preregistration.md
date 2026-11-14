# M-428 preregistration: validate child perspective and narrow-window bound

## Hypothesis

M427 captured a fallback child value of -57 under inherited alpha -38, while an earlier diagnostic called `solve_exact(child, root_player=parent)` and got -24. That comparison may be invalid: the child is the opponent's turn, while `solve_exact`'s root loop always maximizes at its root. First evaluate the child from the side to move and negate its score difference to obtain the original player's utility. Then compare that true minimax value with the shared-window and fresh-table alpha-beta values.

## Protocol

Use only state 20267171:10 and the M423 fallback. From one canonical child state, run the ordinary exact solver with `root_player=child.turn`; convert its returned score to the original root player's perspective. Also run the diagnostic alpha-beta helper with fresh tables using full window [-1e9,+1e9] and inherited window [-38,+1e9]. Compare with M427's shared-table root result (-57). Record nodes, TT probes/hits/cutoffs, maximizing/minimizing cutoffs, and elapsed time. Confirm all runs use the same child state and perspective conversion. The prior -24 child result from root_player=parent is retained only as a documented invalid comparison.

Freeze script/source/prereg hashes before the diagnostic. No solver behavior changes during this experiment.

## Interpretation

If side-to-move exact value converts to -58 (or otherwise <= -38), the root's choice of -38 is consistent and the earlier anomaly was caused by using a maximizing root search when the opponent was to move. If it exceeds -38, the exact solver remains inconsistent and further work is required. Fresh narrow-window values may differ from the full value while remaining valid bounds; interpret only against the converted exact child value and inherited alpha.

No M417 test split, new seeds, strength claims, defaults, or champion changes.

## Reproduction

Build with the repository Rust workflow and run the frozen one-state script using the project virtualenv.
