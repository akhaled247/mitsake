# M1197 current-source search-budget replication

**Scope: frozen-position diagnostic only.** M1183/M1184 compared 4 vs 32 depth-one root trials on earlier engine source and M1126 clusters 1–20. Their utility gate did not pass consistently. The current worktree's `SearchAgent` source has since changed. M1197 tests the same registered budget question against the current source on disjoint M1126 clusters 21–30. This is not a match, keep/revert, strength claim, or champion-adoption route.

## Cohort and treatment

Read only `M1126_control_cluster21_game0.trace.jsonl` through cluster30. For each cluster, choose the earliest trace-order `decision_start` by Mitsake with public `bag_count` 16–45 and at least one legal play under local NWL23. Use one position per cluster; no replacements. Exclude game outcomes and any later hidden rack state.

Compare six equity candidates with 4 paired-sampled depth-one trials against the same six candidates with 32 paired-sampled trials. Both arms use the same position seed and nested sampled opponent racks, current local search/native source, max-score reply, legacy utility, exact-endgame threshold 6, equity candidate pool, and score-sacrifice guard. Measure decision wall time and action legality. Score each chosen root on 128 separately seeded common holdout opponent racks using the existing legacy one-reply utility. Holdout samples are independent of both search arms.

## Frozen analysis

Primary statistic is the mean 32-minus-4 heldout utility delta across ten M1126 cluster IDs. Use the two-sided 95% percentile cluster bootstrap with 20,000 replicates and RNG seed `11970001`. Advance only if the mean is at least **+1.0 point/view** and the interval lower bound is strictly positive. Report action changes, per-view wall times, median/p90/max, and estimated 25-turn side wall for each arm. The time estimate is descriptive; no fixed-clock performance claim follows.

Persist each completed view with public-view and input hashes plus exact source, native, NWL23 lexicon, and local KLV2 hashes. Verify all roots legal and the 4-trial worlds equal the first four 32-trial worlds. Stop on the first malformed view, missing dependency, non-nested samples, illegal action, or incomplete result; no replacement or rerun. No game, opponent call, official benchmark seed, hidden-state input, or champion-default change is authorized by this diagnostic.
