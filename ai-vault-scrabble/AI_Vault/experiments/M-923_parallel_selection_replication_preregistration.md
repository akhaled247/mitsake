# M923: independent serial versus parallel depth-two replication

**Status:** preregistered, zero M923 games invoked. **Date:** 2026-12-02.

## Question and scope

Independently replicate M920's serial versus repaired four-worker parallel depth-two comparison. M920 showed a large reduction in Mitsake's summed Search decision wall time, but its paired spread non-inferiority bound failed. Its data will not be pooled with M923, reused in the estimator, or inspected during this cohort. This study tests the same implementation under a fresh, larger cohort; it is not a world-class-strength claim or promotion authorization.

## Sample size and analysis

The primary strength endpoint is the per-seed game spread difference, parallel minus serial. M920's paired SD was 116.42 points/game. With a non-inferiority margin of −15 and an effect at the M920 point estimate of +15, 100 independent seed clusters provide approximately 84% power for the one-sided 5% paired-t lower bound to exceed −15 (normal approximation; exact t analysis is preregistered). The sample size was fixed before M923 outcomes. Use 100 fresh clusters, one game per arm per cluster. No interim outcome looks, sample-size changes, seed replacement, or pooling with prior cohorts.

Report paired mean and two-sided 95% t interval, one-sided 95% lower bound, win/draw/loss and score rate; and paired log thinking-wall ratio geometric mean, two-sided 95% interval, and one-sided 95% upper bound. Also report decision latency percentiles, full-game wall, Mitsake process CPU, Macondo helper CPU and wall, root work, fallbacks, cap hits, and all raw record hashes. The primary efficiency endpoint is Mitsake's sum of full decision wall times per game, not total game wall or CPU.

## Frozen comparison

Compare `serial_depth2` (parallel rollouts disabled, one native worker) with `parallel_depth2` (same search, four native workers). Both arms use NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, four Macondo threads, 12 candidates per ranking and `equity_score_union` (at most 24 distinct roots), eight depth-two trials per root, legacy spread objective, 6,000 ms per-decision rollout cap, exact-endgame threshold six, identical WESPA rules and seat assignment within each seed pair, same Cloud host and binaries. The arms differ only by the parallel-rollout switch. Arm order alternates by seed parity.

## Seeds, integrity, and stopping

Use only fresh seeds **20297791–20297890**, reservation `M-923_seed_reservation.json`; master seed is frozen by SHA-256 in the source freeze. Before any game, verify no collision against every existing seed reservation and prior benchmark ledger, all source and binary hashes, unchanged M920 and M922 closed dispositions, M918 advance gate, NWL23 lexicon count, executable/runtime identity, and exact registered settings. No game starts until preregistration, runner, and source freeze are immutable and preflight passes.

Stop at the first runtime, configuration, timeout, or integrity failure; retire the invoked and uninvoked seeds, preserve raw data, and do not analyze outcomes. No retries or replacements. Each pair must finish both games; every helper call must succeed; each arm's initial public view, acting rack, and ordered root IDs must match. Every native depth-two decision must report the expected candidate count, eight observed visits per candidate, and finite values. Per-game visits must reconcile to full plus fallback depth-two trials; fallback trials and cap hits must be zero. All 100 pairs must pass integrity before one-shot analysis.

## Gates and promotion

The replication passes only if both co-primary conditions hold: (1) one-sided 95% upper bound for geometric thinking-wall ratio is below 0.95, and (2) one-sided 95% lower bound for paired spread delta is above −15 points/game. This intersection-union rule requires both. A failure keeps the current default. Even a pass supports only a recommendation for a separate integration review and cross-opponent strength ladder; it does not authorize champion promotion or establish top-tier strength.

## Compute limits

Hard maximum: 36,000 cumulative wall seconds for either arm and 57,600 seconds total, on the same host, binaries, rules, and settings. These caps are safeguards, not stopping targets. An arm or total-budget timeout retires the full cohort without outcome analysis. There will be no interim outcomes read to decide whether to continue.
