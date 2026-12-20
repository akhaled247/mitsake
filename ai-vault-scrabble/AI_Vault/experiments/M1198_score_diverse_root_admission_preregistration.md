# M1198 score-diverse root admission diagnostic

**Scope: frozen-position diagnostic only.** M1197 found that 32 rather than 4 trials changed none of ten current-source roots and yielded no holdout utility gain. M1198 tests the distinct hypothesis that `equity` top-6 admission excludes useful high-score actions before reply sampling. It uses disjoint M1126 clusters 31–40 and the current worktree. This is not a match, strength, keep/revert, or adoption route.

## Cohort and comparison

From each `M1126_control_cluster31_game0.trace.jsonl` through cluster40, select the earliest trace-order Mitsake `decision_start` with public bag count 16–45 and at least one legal play under local NWL23. Use one view per cluster, without replacement. Do not inspect outcomes or hidden rack state.

Control: six equity-ranked roots × four depth-one trials. Treatment: the union of the top three equity roots and top three immediate-score roots, deduplicated and sorted by equity, × four trials. This treatment admits at most six roots and cannot use more root-trial evaluations than control. Both arms use identical search settings and seed; paired trial samples share worlds. Report actual candidate-set sizes and overlap.

Score both selected roots on 128 separately seeded common opponent racks per view with one-reply legacy utility. Verify all actions legal, and record exact source/native/NWL23/KLV2 and input hashes. Primary statistic is mean treatment-minus-control holdout utility over ten cluster IDs, with 20,000-replicate percentile cluster bootstrap (RNG seed `11980001`). Advance only if mean gain is at least **+1.0 point/view** and the 95% interval lower bound is strictly positive. Otherwise close with no retuning of this cohort.

No games, opponent calls, official seeds, hidden-state input, or champion-default changes are authorized. Stop without replacement on a missing/invalid view, candidate-set violation, illegal root, non-common sampling, or incomplete artifact.
