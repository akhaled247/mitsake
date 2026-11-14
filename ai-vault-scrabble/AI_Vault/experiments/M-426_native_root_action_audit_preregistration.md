# M-426 preregistration: instrument the inconsistent native root action

## Hypothesis and alternatives

M425 reproduced the same root/child inconsistency in Python and Rust, while Rust uses a different transposition-bound implementation. A shared transition/terminal convention or root-action path may be responsible. For the M423 fallback action, determine whether the native full root action list contains it, whether native `apply_action` accepts it, and what value the root search assigns. Compare that value with a fresh full-window child solve using a new transposition table.

Alternatives include: action omitted by full move generation, native action application rejected, root loop receives a bound/incorrect value due transposition reuse, or root and child utilities use different state/perspective semantics.

## Protocol

Use only canonical M417 training state 20267171:10 and the already recorded fallback/root actions. Add a diagnostic-only native probe that reports complete root legal-action count, target action membership, apply status, terminal utility if applicable, child search value under the root's current alpha/shared TT, and an isolated fresh-table full-window child value. Also verify the Python and Rust `Game` transition produce identical racks, board, scores, turn, terminal status, and end reason after applying the same action. Do not modify solver behavior. Freeze the probe, script, and hashes before execution.

## Gates

The audit localizes the fault only if it distinguishes action-generation/application failure from value-search/utility inconsistency. If the action is found and accepted but root-loop value differs from isolated child value, focus next on alpha-beta/transposition bounds. If transitions differ, focus on state/rules conversion. If the diagnostic cannot capture the shared-table per-action value, report partial localization and do not infer a cause.

No new seeds, M417 test access, champion changes, or strength claims.

## Reproduction

Build the diagnostic native extension with the repository's Rust workflow and run the frozen one-state probe from the project virtualenv.
