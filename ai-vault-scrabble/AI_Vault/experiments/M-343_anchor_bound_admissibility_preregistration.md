# M-343 preregistration: anchor score-bound admissibility

## Question and hypothesis

M-341 identifies repeated best-response generation as the hot path; M-342 falsifies exact state memoization on the registered workload. Test whether a simple optimistic score bound can safely eliminate low-potential anchors before considering a more involved shadow generator.

H343a: for every legal move in the 20 M-335 local positions, the bound for every anchor covered by that move is at least the move's exact score. If admissible, it will also be selective enough to place at least 20% of anchors below the exhaustive best move score on at least 12/20 positions.

## Bound and oracle

For each anchor and orientation, enumerate every board interval containing it with at most seven empty squares. Compute an optimistic main-word score by assigning each new square the maximum face value (10), applying every available new-square letter and word premium, and using exact values for occupied tiles. Add an optimistic cross-word contribution at each new square using adjacent existing tile values and the same maximum face value. Add 50 when the interval uses seven new squares. Take the maximum over intervals/orientations. This deliberately ignores rack composition, legal cross masks, and word validity, so it should overestimate attainable score.

Use exhaustive native legal-play enumeration as oracle. Associate each play with every existing anchor it covers (or center on an empty board). Record bound violations and, separately, the share of anchors whose bound is strictly below the global best exact score. Strict inequality avoids pruning score ties.

## Procedure and gates

Use the same 20 M-335 positions, NWL23, seven-tile racks, and exhaustive legal moves. No production code or search behavior changes. Correctness gate: zero bound violations over all legal plays. Support H343a only if correctness passes and selectivity is >=20% on >=12/20 states. If admissibility fails once, stop and diagnose the formula; if correct but nonselective, reject this bound and design a tighter mechanism. Report move/anchor counts, runtime, and state-level data.

Development-only deterministic audit; no competitive seeds, strength claims, promotion, or default changes. Registered 2026-11-07 before implementation/results.
