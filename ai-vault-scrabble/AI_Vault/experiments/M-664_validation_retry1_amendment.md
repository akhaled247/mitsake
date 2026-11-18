# M664 validation retry 1 amendment

**Date:** 2026-11-16, after the first validation builder attempt and before accessing training labels or evaluating any model.  
**Status:** Prospective protocol correction; original validation block retired.

## Failure and disposition

The first frozen builder attempt on seeds `20294128-20294427` stopped on a logged Macondo parenthesized exchange action `(exch …)`, which the replay parser did not recognize. The attempt is recorded as failed; that entire block is retired and its logs, row targets, summary scores, or metrics must not be used for training, selection, or confirmation. The failure exposed an implementation coverage gap, not evidence about predictive performance. No output dataset was produced. The failure report is retained with the first attempt.

## Correction and fresh cohort

Before training-label access, M664's parser now accepts Macondo `(exch TILES)` and `(Pass)` notation. The replay checks that exchanged tiles are a nonempty multiset available in the actor's rack and that the public bag meets the exchange minimum. Synthetic parser checks cover ordinary tiles, blanks, and pass.

Reserve a fresh validation cohort `20294728-20295027`, disjoint from the retired validation block, M658 training, and the sealed test cohort `20294428-20294727`. Use the existing frozen M664 seed derivation, Macondo v0.13.8/NWL23, 8 threads, one attempt, and 3,600-second cap. Store the retry in a new `M-664_retry1_data` directory; preserve the original failed artifacts. Re-freeze the corrected implementation and all seed/config/source inputs before collection. Run ID-only coverage first, then freeze all raw files before building targets.

All model, sampling, metric, statistical gate, and compute-budget definitions remain as preregistered. If retry 1 fails a correctness/integrity check, retire its whole block and register another prospective correction before any further access. Do not inspect or recover labels from the retired block.
