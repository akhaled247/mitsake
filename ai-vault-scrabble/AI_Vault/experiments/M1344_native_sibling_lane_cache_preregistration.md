# M1344 preregistration — opt-in native sibling lane result cache

## Hypothesis

M1343 found exact repeated lane inputs on 53.6% of eligible sibling calls and 50.9% of anchor-weighted calls. A native exact cache may save move-generation time during depth-two rollout without changing the chosen action. M1343's Python key-construction time is not used as a performance estimate.

## Implementation contract

Add a separate opt-in flag, disabled by default, for a per-thread bounded cache scoped to one native decision. Cache only complete max-score lane summaries. Keys must collision-check exact bytes for orientation/fixed lane, board tiles and blank status, anchors, rack multiplicities, cross masks, and perpendicular contiguous tiles that determine cross-word scoring; premium geometry and generator mode are fixed. The trie/lexicon must remain fixed for the scope. Cache capacity is at most 4,096 entries per worker. An interrupted scan is never inserted. Reconstruct whole-board maximum and legal count with the current semantics, including duplicate single-tile actions across orientations.

## Correctness and comparison

First compare cached and uncached max-score and legal-count results over every sibling board/rack pair in the M1343 cohort, plus focused blank, crossing, premium, edge, and single-tile duplicate fixtures. Then run the same depth-two `SearchAgent` calls with matched seed, support, trials, and all other parameters, balancing arm order AB/BA across the 12 roots. Record action identity, completed work, native wall, whole-decision wall, cache hits/misses, and peak entries. Do not use game outcomes.

Advance only if exact max-score/count and action parity hold, all work completes, and whole-decision wall time improves by at least 10% in the paired median with no root worsening by more than 5%. This is an exploratory performance gate only. Any later strength claim requires a fresh preregistered fair-clock game comparison with game-total thinking time. The default remains off.
