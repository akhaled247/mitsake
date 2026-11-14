# M-429 preregistration: correct fallback continuation perspective

## Motivation

M423 computed continuation utility after a root move by calling `solve_exact(child, root_player=original_player)`. Inspection plus M428 shows the exact solver's root loop maximizes its root score regardless of whose turn is at the child. When the opponent is to move, that call computes the wrong policy. Re-evaluate the nine already-recorded fallback actions by solving from `child.turn` and converting the resulting score difference back to the original player's perspective. No new games or moves are generated.

## Protocol

- Use only the three M420 M417 training/validation states and nine frozen M423 fallback moves. Never open M417 test.
- Reconstruct each state, apply the stored move, assert actor changes unless terminal, and solve nonterminal children with `root_player=child.turn`. Convert utility to original perspective by sign reversal when the side to move differs. Terminal children use direct score difference.
- Report corrected child utility and regret against the frozen uncapped root result, alongside the invalid prior value for auditability.
- Freeze script, source/protocol hashes, and runtime before execution. No engine or evaluation changes.

## Interpretation

Corrected regret must be nonnegative if the uncapped root solver and child solve are consistent. Any negative value triggers a separate correctness investigation. This is a correction to diagnostic interpretation, not a strength result. No test set, new seeds, defaults, or champion changes.

## Reproduction

Run the frozen script from `mitsake` with `.venv` and `PYTHONPATH=.`.
