# M1071 pairwise search distillation: local replay preregistration

**Question.** Can one compact linear pairwise ranker distilled from bounded native matched-world depth-2 value gaps reduce fresh heldout decision regret relative to static equity and the archived budget96 choice, at negligible inference cost?

## Frozen cohort and split

Use only complete, legally replayed candidate turns from `M-1062_progress.jsonl` and `M-1065_progress.jsonl`. Group the two seat-swapped games by base seed; the entire cluster belongs to one split. Assign 14 of M1062's 20 clusters to development by ascending SHA-256 of `M1071:split:<seed>`; the remaining six M1062 clusters and all four M1065 clusters are held out. In each cluster, select one candidate decision from the candidate-starts game nearest 70 bag tiles and one from the other game nearest 35, requiring an applied legal play and bag count 15–90. Freeze public views, archived actions, source hashes, and cluster membership before native value calls. No M1062/M1065 action/value artifacts are training labels.

## Candidate support and teacher

Reconstruct the public `PublicView`, enumerate legal actions, and verify the archived action is legal. Candidate support is the eight static-equity leaders plus the archived budget96 action if absent. Preserve both baselines: static-equity top action and archived budget96 action. The reference is native batch `native_diagnostic_depth2_trial_values` (M736), whose evaluator follows the same legal-state max-score depth-2 path as `native_diagnostic_depth2_trial_value`. It evaluates common hidden-rack and evaluator worlds for every candidate at a root while sharing root generation. Worlds derive only from public unseen tiles and root identity; source game hidden racks, draws, and future events are not used. A seedless direct-versus-batch value parity preflight must pass before collection.

Start with 32 paired worlds for every candidate. For each action pair, compute its paired mean gap and a two-sided 95% Student-t interval. If the interval includes zero, extend that pair to 64 worlds; include only pairs whose 64-world interval excludes zero. Exclude all remaining ambiguous pairs from training. Train one root-balanced soft pairwise logistic linear ranker over the existing 33 `action_features`; temperature 2.0, L2 alpha 10, 100 Newton iterations. No hyperparameter tuning or feature selection.

## Heldout evaluation and stop rule

Fit on development roots only. On each heldout root, freeze choices from the ranker, static equity, and archived budget96 action before a separate 128-world common-random-number validation stream. Primary local metric is paired heldout reference regret per root; summarize by seed-cluster bootstrap, with actions and decision latency. Also report teacher pair-sign agreement between independent discovery halves where both halves exist, the number of stable/ambiguous training pairs, and action legality. This is model-based regret, not W/D strength evidence.

Do not integrate or run self-play unless the heldout mean regret is lower than both baselines and the seed-cluster 95% interval excludes zero for ranker-minus-each-baseline, with complete legality and measured inference cost. Otherwise retain no model and report the measured bottleneck. No engine defaults, official seeds, external panels, or M1038 changes.
