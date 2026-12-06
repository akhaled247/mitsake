# M950 preregistration: common-world sampling and root-ranking stability

## Question and scope

Does Mitsake's existing `pair_trial_samples` option, which evaluates every root against the same sampled opponent racks and tile draw orders, improve the stability and heldout ranking quality of 8-trial depth-two selection at the same candidate×trial budget? This tests the established paired-world Monte Carlo technique used by Macondo SIMMING. M949 was retired before its registered panel was collected: its out-of-panel pilot exposed missing visit accounting in the paired-world selector. The accounting correction is part of the frozen M950 implementation and passed the out-of-panel visit and selection-integrity checks. This study is limited to the variance/ranking mechanism and authorizes no production-default or strength claim.

## Fresh positions and hidden worlds

Reserve seeds **9501001–9501020** for 20 NWL23/WESPA Greedy-vs-Greedy games. Capture one public position after exactly 12 completed plies per seed. No actual hidden opponent racks are retained or used. In each position, sample 64 opponent racks uniformly without replacement from the public unseen multiset and evaluate every production root candidate on those same 64 worlds with Mitsake's native legacy depth-two evaluator (`max_score` reply, spread objective, exact same transition). These reference worlds are independent of every search replicate.

## Arms and fixed compute

- **Independent arm:** native depth-two search with `pair_trial_samples=false`.
- **Common-world arm:** the same native depth-two search with `pair_trial_samples=true`.

Each arm runs 24 search replicates per position, each with a 12-target `equity_score_union` (deduplicated top-12 static-equity and top-12 score roots; log the resulting support size) × 8 trials, one native worker, score-only inner evaluation, legacy transition, spread objective, uniform allocation, and a 6,000 ms cap. Within each replicate pair, both arms use the same deterministic search seed. Each arm therefore evaluates the same root support and number of trials; any cap, missing root, or incomplete trial invalidates the position. Record every selected action, every candidate's 8-trial mean, visit counts, elapsed wall, and heldout per-candidate values. Run a two-call warmup per mode on an out-of-panel pilot seed before freezing; pilot artifacts are excluded.

## Analysis

For each replicate, calculate Spearman rank correlation between the 8-trial candidate means and the independent 64-world candidate means; if a rank vector is constant, define its correlation as zero and report the count. Average replicate correlations within position; compare common-world minus independent correlations with a paired-seed t interval. Also report action-selection modal share/entropy, selected-action holdout utility, production candidate count, visits per candidate, and paired time ratio. The primary diagnostic signal is mean rank-correlation gain ≥0.05 with a two-sided 95% paired-seed t interval lower bound >0. Secondary value safeguards require the 95% lower bound on common-world minus independent selected-action holdout utility to exceed −1.0 points/decision, all action/root/visit integrity checks to pass, and the one-sided 95% upper bound on paired wall ratio to be ≤1.02.

Freeze protocol, scripts, fresh public states, native/source/lexicon hashes, and host before reading the search outputs. If any integrity check fails, stop and retire the whole block; no replacement, partial metric review, or tuning on this cohort. A positive diagnostic only justifies designing a separate fresh competitive comparison. It does not authorize a model promotion.
