# M-425 preregistration: compare independent exact solvers on the counterexample

## Hypothesis

M-424 established a parent/child inconsistency in the Rust exact path, but did not distinguish alpha-beta/transposition error from legal action or terminal/state semantics. The Python exact endgame solver is independently implemented and can serve as a diagnostic comparator on the same canonical state. Run it on the one registered state, then compare values for the Rust-chosen immediate-out action and M423 fallback action, applying each from clones of the same state. Stop the Python exact root solve if it exceeds 180 seconds; record timeout without changing the budget.

## Protocol

- State: M417 training seed 20267171, turn 10 only; recreate one canonical `Game` from its public view. Assert player/turn, racks, scores, board, mode, bag, and legality before each solve.
- Compute Python uncapped root result. Compute Rust uncapped root result. Apply each implementation's chosen move and solve each child with both engines where the state is eligible; terminal children use direct utility. Also obtain Python legal root set and verify each tested action appears.
- Record exact values, nodes, wall time, and every state/action mismatch. Freeze runner, source hashes, and preregistration before execution.

## Interpretation and stop conditions

If Python and Rust agree on root and tested child values, investigate runner perspective/state handling. If Python selects the ?24-or-better line but Rust reports ?38, the Rust search/action path is falsified. If both report inconsistent parent/child values, inspect shared rules/state conversion and do not trust either as an oracle. Do not edit either solver during this diagnostic. Stop if the state invariants or legality checks fail.

No new seeds, M417 test access, strength claims, production changes, or promotion.

## Reproduction

Run the frozen diagnostic with `mitsake/.venv` and `PYTHONPATH=.` from the `mitsake` project directory.
