# M1359 preregistration — board-transpose search equivariance

## Question

Does the production depth-one 6×4 policy choose materially different moves when a public position is transposed across the Scrabble board's main diagonal? The premium map and rules are transpose-symmetric. This screen separates legal move-set/score parity from ordinary finite-search instability; it does not assume different tied actions are errors.

## Cohort and checks

Use the first 20 eligible roots from distinct local self-play games with fresh seeds 13590101–13590180, excluding all M1350–M1358 states and seeds. Admit nonempty boards with bag count ≥15 and total rack tiles >6. Freeze roots in seed/game order before search. No official seeds or match outcomes.

For each root, construct its exact main-diagonal transpose with all public fields preserved. First enumerate complete legal moves in both orientations; map transformed coordinates back and require exact identity and score-set equality. Then run current champion 6×4 depth-one SearchAgent on each orientation with the same root seed, 2,000 ms decision deadline, and independent normal search streams. Map the transposed selected move back. Record exact action equality, score difference, tie-class status (same score), move-set parity, full work, and elapsed time. Enforce ≤2,050 ms per decision.

## Decision rule

Any legal move-set/score mismatch is a correctness failure and stops the route. If fewer than four mapped choices differ, or all differences select an equal-score static tie, close as negligible or tie-order-only; no outcomes are evaluated. If at least four choices differ and at least two have unequal static scores, authorize a separately frozen terminal continuation on fresh paired public-consistent worlds, treating transpose-mapped actions as the pair. This remains diagnostic; any implementation or strength claim requires an independent held-out cohort and normal adoption criteria. No post-result threshold changes.
