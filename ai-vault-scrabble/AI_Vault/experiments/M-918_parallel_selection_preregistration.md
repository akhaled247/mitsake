# M918: repaired parallel selector efficiency screen

**Status:** preregistered, uninvoked. **Date:** 2026-12-02.

## Question

Does the repaired four-worker parallel depth-two path preserve strength while reducing Mitsake thinking wall time compared with the serial depth-two path, under matched root support and rollout work?

## Frozen arms

- `serial_depth2`: Mitsake parallel rollouts disabled.
- `parallel_depth2`: the same search with parallel rollouts enabled and four native workers.

Both use NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, four Macondo threads, 12 candidates per ranking, `equity_score_union` (at most 24 distinct roots), eight depth-two trials per root, legacy spread objective, six-second per-decision rollout cap, exact endgame threshold six, and the same game/rule configuration. The arms differ only in Mitsake's parallel-rollout switch. Same host and binaries for both. The serial arm uses one native search worker; parallel uses four. Expected scheduled work is identical: eight root trials for every admitted candidate in each native decision. Different full-game trajectories can produce different numbers of decisions; report game totals as observed.

## Fresh seed block and schedule

Use seeds **20297706-20297710**, one game per arm per seed. Keep the search seat assignment identical within each pair; alternate which arm runs first by seed parity. NWL23 and Macondo are permitted by the current user instruction. No other seeds, retries, replacements, or extensions.

## Integrity gates

Stop on the first runtime, configuration, or integrity failure; retire the invoked and uninvoked block, preserve raw files, and do not analyze game outcomes. Every arm must complete one untruncated game, use the pinned lexicon/opponent/rules, and have successful Macondo helper records. Matched initial public view, acting rack, and ordered root IDs must agree within each seed pair.

For every native depth-two decision, diagnostics must contain exactly the reported candidate count, eight observed visits per candidate, and a finite mean for every visited candidate. Across the game, summed per-root visits must equal `depth2_trials_full + depth2_trials_fallback_depth1`. Any fallback trial or cap hit fails this screen. Exact endgame turns are allowed and contribute no rollout-root visits. This gate specifically protects against the parallel visit-accounting defect found after M916.

No outcome peeks until all five pairs pass every integrity gate. Analyze only after a closed five-pair cohort.

## Outcomes and uncertainty

Primary strength guardrail: per-seed spread delta (parallel minus serial), with mean and two-sided 95% paired cluster-t interval over five seed clusters. Report W-D-L and score rate per arm descriptively.

Efficiency outcome: per-game sum of Mitsake full decision wall times. Report geometric mean parallel/serial ratio, two-sided 95% interval on the log ratio, and one-sided 95% upper bound. Also report decision latency percentiles, full-game wall, Mitsake process CPU, Macondo helper CPU/wall, and actual trial counts as diagnostics.

## Stop/advance rule

This five-pair screen cannot promote a change. Advance to a separately frozen 20-pair confirmation only if all integrity gates pass, the geometric thinking-time ratio is at most **0.95**, the paired spread mean is at least **−15 points/game**, and the paired 95% CI lower bound is greater than **−50 points/game**. Otherwise close the package without promotion. A 20-pair confirmation would require a one-sided 95% upper bound on time ratio below **0.95** and a one-sided 95% lower bound on paired spread above **−15 points/game**; even passing those supports only a documented efficiency integration decision, not world-class strength or champion promotion.

## Compute and time limits

Maximum one hour per arm and two hours total. The same 6,000ms decision cap and fixed per-root trial budget apply to both arms; any cap/fallback use stops analysis. The preregistered screen is exploratory, no early stopping for observed outcomes, no treatment tuning on these seeds, and no default/champion change.
