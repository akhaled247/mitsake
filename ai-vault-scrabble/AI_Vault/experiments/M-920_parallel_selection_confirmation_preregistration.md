# M920: serial versus parallel depth-two confirmation

**Status:** preregistered; zero games invoked. **Date:** 2026-12-02.

## Question and decision

Confirm whether the repaired four-worker parallel depth-two search preserves game strength while lowering Mitsake thinking wall time against the serial depth-two implementation. This is a configuration integration confirmation, not evidence that Mitsake is world-class and not a champion promotion.

M918's preregistered five-pair screen passed its advance gate. M919 stopped before a game completed because its runner generated a malformed 32-character Macondo master seed. M919 is retired and its results are not used. This M920 block is fresh and includes a freeze-time check that rejects a master seed unless it contains exactly 64 hexadecimal characters.

The only permitted conclusion from a passing result is to recommend integrating this parallel path as the normal depth-two execution configuration, subject to code review and a separate cross-opponent ladder check. Failure means keep the current default and close this candidate. No interim looks or tuning are allowed.

## Frozen arms

Compare `serial_depth2` (parallel rollouts disabled, one native worker) with `parallel_depth2` (same search, four native workers). Both arms use NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, four Macondo threads, 12 candidates per ranking, `equity_score_union` (at most 24 distinct roots), eight depth-two trials per root, legacy spread objective, 6,000 ms per-decision rollout cap, exact-endgame threshold six, identical WESPA rules and seat assignment within each seed pair, same Cloud host and binaries. The arms differ only in the parallel-rollout switch. Report actual work, CPU, helper timings, thinking wall, and full game wall.

## Seeds and schedule

Use only fresh seeds **20297731–20297750**: 20 seed clusters, one game per arm per seed. Alternate arm order by seed parity. Seed/master reservation is `M-920_seed_reservation.json` and `M-920_master_seed.txt`. M918 and M919 seeds, and all earlier blocks, are excluded. No retries, replacements, additions, or stopping based on observed outcomes.

## Integrity gates

Before invocation, freeze-time validation must verify a 64-character hexadecimal Macondo master seed, all source and binary hashes, the M918 advance gate, the NWL23 lexicon count, and the fresh seed range. Stop on the first runtime, configuration, or integrity failure; retire the invoked and uninvoked block, preserve all raw outputs, and do not analyze outcomes. Every arm must finish one untruncated game with the pinned NWL23 lexicon, Macondo opponent/version, rules, executable hashes, and search settings. Helper records must all succeed. Within each cluster, the initial public view, acting rack, and ordered root IDs must match.

Every native depth-two decision must report exactly the candidate count, eight observed visits per candidate, and a finite value for each visited candidate. Per-game summed root visits must reconcile exactly to `depth2_trials_full + depth2_trials_fallback_depth1`; fallback trials and cap hits must be zero. Exact-endgame decisions are allowed and contribute no depth-two visits. No score inspection until all 20 clusters pass, followed by one-shot analysis. No seed replacement after any failure.

## Outcomes and uncertainty

Primary strength measure: per-seed spread delta, parallel minus serial. Report its mean and one-sided 95% paired cluster-t lower confidence bound, along with the two-sided 95% interval and W-D-L / score rate. Primary efficiency measure: per-game sum of Mitsake full decision wall time; report the geometric-mean parallel/serial ratio and one-sided 95% upper confidence bound from a paired t interval on log ratios. Also report two-sided log-ratio interval, decision latency percentiles, full-game wall, Mitsake process CPU, Macondo helper CPU and wall, decision counts, and actual root trial/fallback/cap counts.

## Confirmation gate

Pass only if **both** co-primary conditions hold: (1) one-sided 95% upper bound for the geometric thinking-wall ratio is **below 0.95**, and (2) one-sided 95% lower bound for paired spread delta is **above −15 points/game**. This is an intersection-union guardrail; both conditions are required. A failed gate does not authorize a search default change. A pass only supports documenting an efficiency integration decision after code review; it does not establish top-tier strength, broad opponent robustness, or champion status.

## Compute and time limits

Maximum two hours cumulative per arm and four hours total. Same fixed eight trials per admitted root and six-second per-decision cap in both arms. These are hard stop limits, not targets. The same hardware and runtime must serve both arms. Any timeout or cap/fallback use invalidates analysis and retires the full seed block.
