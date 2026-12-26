# M1366 preregistration: symbolic endgame move ordering

**Status:** frozen before implementation. **Route:** exploratory exact-search efficiency diagnostic; no seed registry rows, competitive games, or champion changes.

## Hypothesis

The frozen M669 symbolic ranker orders bag-empty exact-search actions closer to terminal value than immediate score alone. Using it only to order alpha-beta actions may reduce search nodes while preserving the exact minimax value and selected action. This differs from M670: it changes internal search order, not a timeout fallback. M668's compact-key prototype is excluded because its full-solver speed ratio was only 1.0012x.

## Candidate and control

- **Control:** existing internal order mode 2 (favorable immediate score, then history score).
- **Candidate:** order by the unchanged M669 expression `move_score - (leave_tile_points / leave_count) - 2 * leave_tile_points`, with the mover maximizing when it is the root player and minimizing otherwise. Division by zero uses the M669 protected-division rule. No learned parameters, labels, or M669 held-out outcomes are refit or inspected.
- Search objective, legal actions, transposition table, pruning, tie behavior, and exact solver remain unchanged. This option is diagnostic only and stays off all production defaults.

## Cheap falsification screen

Use the existing 16 deterministic exact-solver fixtures solely as an implementation smoke and mechanism falsifier. Compare control/candidate on identical states and lexicon, alternating arm order for five paired repetitions. Record exact action/value parity, node counts, and elapsed time. Advance only if all 16 exact results match, candidate median paired node count is at least 10% lower, and no fixture has more than 20% extra nodes. Otherwise remove the prototype and close with no inference. Synthetic fixtures cannot establish transfer or strength.

## If the smoke passes

Freeze a separate fresh, reachable NWL23 development cohort from new local seeds, disjoint from M669/M670 and all reused public-position datasets. Compare exact root values/actions and node counts on complete exact solves under identical search budgets. Measure timeout completion only in a later separately registered route. Do not inspect M669 held-out artifacts or use prior positions as labels. No Macondo panel, external-strength inference, or default change is permitted by M1366.

## Interpretation

Exact parity is a correctness condition. A node reduction on synthetic fixtures is only a mechanism signal; it is not a speed or playing-strength claim. Any incorrect value/action, missed completion, or failed registered node gate rejects the prototype. Preserve all raw paired fixture results and the source diff.
