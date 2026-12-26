# M1409 preregistration — high-score versus rack-out-first exact root order

## Hypothesis

M1408 showed root order materially affects bounded W/D/L completion, but moving a single production action first reduced completion by 15.3 points. A smaller, domain-motivated test compares the solver's existing high-score-only root order (mode 1) with its rack-out/more-tiles/high-score order (mode 2). Mode 1 may reach an immediate score-led win proof before spending time on rack-out candidates; mode 2 may be better when going out settles the game.

## Implementation and fresh cohort

Expose the existing root-order mode as an opt-in native diagnostic argument, preserving mode 2 as the default. No root is pruned, no evaluator or time budget changes, and all other ordering/search semantics stay fixed. Run 300 fresh M1122-style local games, seeds 140910001–140910300. At each first unfinished bag-empty root with 7–14 combined rack tiles, call both mode 1 and mode 2 on the identical state, each with 100 ms and max rack size 14. Alternate call order by seed parity. Persist no position, move, or tile assignments.

## Advance gate

Advance only if at least 20 roots are eligible, mode 1's completion rate exceeds mode 2 by at least 0.10 absolute, and categories agree on all shared completed roots. Otherwise reject mode 1 and restore the default-only API. This is proof-search efficiency evidence, not playing-strength evidence or promotion.

## Integrity

Fresh seeds are disjoint from M1404–M1408. NWL23 remains local. Freeze source, extension, runner and protocol before smoke/main. Unproven roots stay unknown. No official benchmark seed or production default changes.
