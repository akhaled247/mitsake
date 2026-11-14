# M-344 preregistration: rack-aware anchor score bound

## Question and hypothesis

M-343's safe bound had zero violations but zero selectivity because it assigned every new square an unavailable 10-point tile. Test whether a stronger admissible relaxation can be obtained by assigning the actual rack's tile values to new squares in score-maximizing order.

H344a: the rack-aware bound has zero violations for every exhaustive legal move and is strictly below the global best exact move score for at least 20% of anchors on at least 12/20 positions.

## Bound

For each anchor and orientation, enumerate every interval containing the anchor with at most seven empty squares. For each interval, compute the exact existing-tile main-word contribution and the product of new-square word premiums. For each empty square, compute its score coefficient from its letter premium, the interval word multiplier, and any existing perpendicular word contribution. Assign the actual rack's tile face values to these coefficients in descending order, using no more rack tiles than empty squares. Add the bingo bonus only for seven new tiles. Maximize over intervals and orientations.

This relaxes word legality and rack-letter compatibility but uses the actual multiset of tile face values; it must remain an upper bound. Exhaustive native move scores remain the independent oracle. A move contributes its score to each anchor it covers. Pruning selectivity counts only bounds strictly below the global best score.

## Procedure and gates

Repeat the exact M-343 20 positions, NWL23, and exhaustive legal-play enumeration. Do not change engine behavior. Correctness requires zero violations across every move/covered-anchor pair. Support H344a only if correctness passes and selectivity is >=20% on >=12/20 states. Any violation fails immediately and is retained for diagnosis. Correct but nonselective means this relaxation is not useful; consider a better per-anchor branching bound rather than adding search code.

Development-only audit, no strength or promotion claim, no competitive seeds, no defaults changed. Registered 2026-11-07 before implementation/results.
