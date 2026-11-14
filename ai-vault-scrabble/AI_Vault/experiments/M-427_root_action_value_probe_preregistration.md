# M-427 preregistration: capture root-loop value for the counterexample action

## Hypothesis

M426 showed identical complete root action sets and identical one-ply transitions in Python/Rust, but Rust's root result still violates parent/child minimax consistency. The remaining uncertainty is whether the root loop assigns the fallback action an invalid value under its inherited alpha/shared transposition table, or whether it computes a correct value but later loses it during move selection/result serialization.

## Protocol

Use the single canonical state 20267171:10 and M423 fallback action. Add a diagnostic-only probe to the native exact root loop that records, for this action: generated index, apply success, incoming alpha/beta, alpha/beta after any TT probe, returned child value, memo hit/bound type, and root best value before/after selection. Run exact root solve once with existing semantics. Separately evaluate the same applied child with fresh memo/history and full window, then compare terminal utility and the native/Python continuation values. No solver behavior changes.

Freeze diagnostic source/script and hashes before execution. Verify probe action key matches the M423 fallback, and preserve the existing source/runtime. Do not open M417 test.

## Interpretation

If the root loop's returned value for the fallback is -38 while a fresh full-window child solve is -24, the issue lies in alpha-beta/TT bound propagation or search state. If the loop value is >-38 but final result still chooses the immediate-out play, the root update/selection path is wrong. If both values agree, revisit terminal/utility conventions. Report only observed values; do not patch the solver in this diagnostic.

No new seeds, strength claims, production defaults, or champion promotion.

## Reproduction

Run the frozen single-state diagnostic with the project Rust extension and `.venv`; record exact JSON output and analysis manifest.
