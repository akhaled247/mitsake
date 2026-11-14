# M-424 preregistration: exact minimax parent/child consistency audit

## Triggering observation

M-423's three diagnostic states showed the uncapped exact root solver reporting values below the exact continuation utility of legal fallback actions. For example, state 20267171:10 reported root value -38 while the returned fallback's child solve reported -24. Under a consistent exact minimax objective, root value must be at least every legal root action's exact child value when the root player is maximizing. This is a correctness anomaly, not a strength result.

## Hypothesis and alternatives

Primary hypothesis: the exact solver, its legal-action enumeration, or terminal-state scoring violates parent/child minimax consistency. Alternatives: root player perspective is misidentified; public-view reconstruction differs between evaluations; the child action differs from the root state's legal action; the child solve does not represent the same utility convention; transposition bounds return an invalid value; or the runner compares incompatible results.

## Protocol

Use only the already opened M417 training state 20267171:10. Reconstruct one canonical game snapshot once and clone it for every evaluation. Assert `turn == root_player`, identical racks/board/scores/mode, empty bag, and legal action application. Obtain uncapped root result. Apply its chosen root move and solve the child. Separately apply M423's fallback move from the same snapshot and solve that child. For terminal children compute utility directly. Independently compute child action values with the uncached/no-transposition path or a minimal exhaustive reference for this <=6-tile state, if feasible. Compare root reported value to each child value.

Capture move-generation action-set parity, apply failures, terminal adjustments, root/child turn and score deltas, transposition-bound probes, and exact node counts. Add deterministic Rust fixtures for any minimized counterexample. Do not modify solver semantics until the failure is localized and preregistered.

## Gates

The exact oracle is trusted only if root value equals the chosen child value and is no less than every tested legal child value, with matching state, perspective, and scoring. Any counterexample rejects the solver as an oracle and blocks strength/fallback-regret claims. No new game seeds, M417 test access, production-default change, or champion promotion.

## Reproduction

Freeze the diagnostic script and source references, then run it with the project virtualenv. All comparisons are on one canonical training snapshot; no repeated cohort testing.
