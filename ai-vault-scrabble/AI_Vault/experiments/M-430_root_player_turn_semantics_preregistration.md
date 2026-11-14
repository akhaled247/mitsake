# M-430 preregistration: exact root action respects side to move

## Hypothesis

M-428/M-429 found that `solve_exact` maximizes at its root even when the requested `root_player` is not the player to move. This makes arbitrary-perspective child evaluations wrong and caused the M423?M427 false alarm. Production exact decisions currently pass the acting player, so the discovered API edge may not alter that branch; fixing it makes the solver's documented root perspective correct for all legal states and enables sound continuation analysis.

## Treatment

In Python and Rust `solve_exact`, choose the root action by maximizing when `state.turn == root_player` and minimizing otherwise; update alpha or beta accordingly. Apply the same semantics to the bounded exact API and diagnostic root probe. Recursive alpha-beta remains unchanged. Preserve tie-breaking/order for the existing maximizing production path.

## Correctness tests

Use an existing small nonterminal empty-bag fixture with `state.turn != root_player`. Compare Python and Rust root values to the independent exhaustive minimax oracle, and verify the chosen root action attains that value. Add a Rust unit test comparing `solve_exact(state, other_player)` with the exhaustive `oracle_value`. Also retain existing parity/bounded-solver tests. The current `root_player == state.turn` result/move must remain unchanged on existing exact fixtures.

## Gates and limits

Pass requires all perspective fixtures match exhaustive minimax, Python/Rust parity, and no regression on the current-player exact fixtures or bounded exact tests. No strength claim is made. This corrects API/diagnostic semantics; it does not promote the incomplete bounded fallback. No test-split access, new game seeds, production-default change, or champion promotion.

## Reproduction

Run focused exact Python and Rust tests, then rebuild the release extension and rerun endgame parity tests. Record frozen code, tests, runtime, and results.
