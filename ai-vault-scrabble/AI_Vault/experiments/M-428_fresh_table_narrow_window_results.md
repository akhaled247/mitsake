# M-428 results: correct child perspective and narrow-window bounds

The fallback child is player 0 to move while the evaluated root perspective is player 1. Solving exactly for player 0 returns +58; converting to player 1 gives ?58. The apparent ?24 continuation from M423?M427 came from asking the solver to maximize for player 1 while player 0 was to move, which is an invalid use of its current root-loop semantics.

The diagnostic alpha-beta helper on the same child returns ?58 with a full window (118 nodes) and ?52 with inherited alpha ?38 (79 nodes). The actual shared-root search returns ?57. All narrow-window values are at or below alpha and are valid fail-low upper bounds; they do not contradict the full value ?58. The root's immediate-out value ?38 is better for player 1, so selecting it is consistent.

This resolves the apparent M424/M425/M427 minimax inconsistency on this position. It also exposes an API edge case: calling `solve_exact` with `root_player != state.turn` still maximizes at the root. The production engine's exact-decision call uses the side to move; M430 will make the general API's root action selection honor whose turn it is. No strength inference or champion change.
