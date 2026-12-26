# M1299 budget96 switched-root counterfactual diagnostic

**Status:** prospective development diagnostic; not an independent strength comparison. Recorded before any M1299 terminal rollouts.

## Question and fixed states

Do the choices made by M1295's E4+S8 budget96 candidate on public states where it differs from the 6x4 control improve terminal W/D value when each root action is evaluated on matched hidden worlds? M1298 found exactly 35 SearchAgent switches across 20 M1295 seed clusters. Include one state per cluster: the switch with the smallest `(game_index, turn_index)` in that seed, chosen without outcome fields. Do not replace clusters or use later switches.

## Counterfactual procedure

For each of the 20 public views, sample four hidden rack/bag assignments from its actor-public unseen multiset, using deterministic assignment hashes unique to M1299. Pair the exact same assignment across control and budget96 root actions and across two fixed continuations: max-score and current depth1 SearchAgent (6x12, 200 ms). Both policies control both seats through terminal WESPA settlement after the recorded root. Replay every trace; require legal actions, conserved inventory, terminal settlement, complete pair coverage, no hidden-state output and deterministic same-world replay.

## Analysis

Primary descriptive diagnostic: budget96-root minus control-root W/D points, averaged within each seed cluster, separately by continuation policy; show 20-cluster percentile bootstrap 95% intervals (20,000 draws; fixed seed 12990101), sign counts and spread support. Record runtime. No training, refitting, thresholds on individual states, or filtering by game outcome. A joint positive screen (mean >= +0.05 and CI lower >0 under both continuations) may justify a separately registered fresh-data follow-up only. It cannot overturn M1295, prove engine strength, or authorize integration/default changes because the states and action switches were selected from M1295's panel.

No M1295 seed is reused for another match. M1297's exposed holdout data and all M1297 seeds are excluded.
