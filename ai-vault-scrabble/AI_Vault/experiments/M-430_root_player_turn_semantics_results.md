# M-430 results: exact root action respects side to move

## Finding

The `root_player != state.turn` path was incorrect. Before the fix, the Python exact solver returned 19 for the override fixture while the exhaustive minimax oracle returned 5; the Rust perspective regression returned 1 where the exhaustive value was ?9. Both implementations selected the root action as if the score-perspective player were moving.

Updated Python and Rust exact root loops now maximize when the player to move is `root_player` and minimize otherwise. The bounded Rust root loop and diagnostic root probe use the same rule. The ordinary production path where the acting player equals `root_player` retains its prior maximize behavior and move ordering.

## Verification

- New Rust regression compares opposite-perspective exact value with exhaustive `oracle_value`; it passes, including a completed bounded solve.
- Three bounded exact Rust tests pass.
- `tests/test_endgame_oracle.py` and `tests/test_rust_endgame_parity.py`: 8/8 pass after rebuilding the release extension.
- The corrected root-perspective fixture now matches the exhaustive oracle in both Python and Rust.

This is a correctness/API fix, not a playing-strength claim. It does not change champion/default settings or promotion status. M417 test data remained unopened.
