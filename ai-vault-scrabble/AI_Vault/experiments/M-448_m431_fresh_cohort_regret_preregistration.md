# M448: Conditional M431 move-regret confirmation on M447 states

## Opening condition

Run only after the frozen M447 public audit passes hashes, schema/privacy checks, seed coverage, and finds at least five of fifteen validation game groups with one or more eligible high-branch rows. If fewer than five groups qualify, classify M448 as a source-feasibility failure and open no validation action/value/regret data.

## Frozen comparison

Use every eligible validation row, grouped by seed. For each public view, compare:

- **Baseline:** identical `SearchAgent` configuration with `exact_endgame_keep_completed_action=False`.
- **Treatment:** same configuration, seed, candidate pool, move ordering, and time budgets, with the M431 option enabled.
- Each decision uses a 5,750ms exact solver budget and a 6,000ms overall decision deadline. Alternate arm order by row index.
- Reconstruct the bag-empty game from public state; its unseen multiset is the exact opposing rack. Independently solve the full exact root and exact continuation utility for each returned move using the unchanged native oracle.
- Cap the complete analysis process at 3,600 seconds with an external process-tree watchdog; no partial result is eligible for the primary gate.

## Primary outcome and gates

Primary: validation game-macro mean treatment-minus-baseline exact continuation regret. Report each eligible game group's paired mean, all row outcomes, number of incomplete solves and differing actions, legal-return status, and wall time.

The frozen M433 prediction passes only if the game-macro mean is below zero, at least three of the eligible validation groups improve, every returned action is legal, and every decision is at most 6,250ms. If both arms complete every eligible solve, classify as a no-signal for the timeout-incumbent mechanism. Any illegal return or wall-cap breach fails. No tuning, repeated validation analysis, or threshold changes.

This is move-regret evidence on a source-conditioned position set, not competitive playing-strength evidence. M431 remains opt-in/default-off; champion, EX-182, ladder, and promotion gates remain unchanged.
