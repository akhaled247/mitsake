# M1249 reply cross-mask hoist performance screen

## Question

Does reusing the cross-mask vector for a candidate's unchanged post-move board reduce native depth-two common-rack search time enough to increase completed work under the existing decision cap?

## Mechanism and falsifier

`pack_cross_masks(board_after, trie)` depends only on the post-move board and lexicon, but `search_choose_legacy` currently reconstructs it once for each sampled opponent rack. The candidate computes it lazily at the first completed trial and reuses it for later trials of that candidate. The hypothesis is falsified on the registered smoke if the treatment fails to reduce median search wall or completes fewer full trials than baseline.

## Comparison

Use the deterministic M1241 test position from game seed `124039999` after four GreedyAgent turns, with its existing six-root/four-trial depth-two settings, common trial racks, partial opponent-rack draw, and 2,000 ms rollout-depth cap. Compare the frozen current source (baseline) against only the lazy cross-mask reuse change (treatment). Run 12 searches per build in a fresh process after one warm-up; report median and range of `last_stats.wall_seconds`, completed full trials, unique roots, and legality. Preserve build/source identities and raw measurements. A timing result is a one-position micro-screen only: no match strength claim and no champion/default change.

## Decision

Keep the optimization for broader evaluation only if the treatment's median wall is lower, completed full trials do not decrease, and all returned moves remain legal. This diagnostic does not authorize a strength claim or champion promotion. No official match seeds are reserved or consumed.
