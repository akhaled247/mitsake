# M925: stack-backed equity leave timing and non-inferiority replication

**Status:** preregistered; zero M925 games invoked. **Date:** 2026-12-02.

## Motivation and scope

M924 compared the pre-change and optimized binaries, but its first pair failed the preregistered requirement that the two entire game trajectories remain identical. Both games independently passed runtime, tile/rack, and search-work integrity; the opening public state, rack, ordered roots, and first move were identical, while trajectories later diverged. M924 is retired as required, and no spread, score, or other game outcome was analyzed. Separate stochastic games can diverge after a matched opening even when the paired engine protocol is sound. M925 therefore uses the standard paired-game design: verify initial public-state/rack/root parity, then analyze each complete game as a valid observation without requiring trajectory identity.

The treatment is unchanged: fixed-size stack buffers build the leave for legal racks in `scrabble_native::evaluate::equity`; the baseline retains the allocation-based path. Both binaries and the source change are frozen in `M-925/source_freeze.json`. This is an optimization screen, not a world-class-strength claim or champion promotion.

## Sample, endpoints, and uncertainty

Use 100 fresh seed clusters, **20297911–20298010**, one complete game per arm per cluster. Sample size, seeds, endpoints, and gates are fixed before game invocation. No interim outcome reads, replacements, stopping based on observed outcomes, or pooling with earlier experiments.

The primary efficiency endpoint is the ratio of treatment/control sums of Mitsake full-decision wall time per game. Report its geometric mean, two-sided 95% paired-t interval on log ratios, and one-sided 95% upper bound. Efficiency passes only if that upper bound is below **0.95**. The strength endpoint is paired spread, treatment minus baseline; report its mean, two-sided 95% interval, and one-sided 95% lower bound. Strength passes only if that lower bound is above **−15 points/game**. Also report win/draw/loss and score rate, decision latency percentiles, full-game wall, Mitsake CPU, Macondo helper wall/CPU, root work, fallbacks, cap hits, and raw-record hashes.

The 100-cluster cohort matches M923's validated scale and fits the registered maximum 16-hour host budget. M923's paired spread SD was 110 points/game; at zero expected effect, this sample has only about 39% power to clear the −15 margin. The gate is intentionally retained as a conservative promotion safeguard, so an inconclusive interval means no integration recommendation and requires a separately preregistered larger cohort before a preservation claim.

## Frozen match conditions

The arms differ only in the native extension binary. Both use NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, WESPA rules, the same Cloud host, four Macondo threads, four native parallel workers, 12 candidates per ranking with `equity_score_union`, eight depth-two trials per candidate, legacy spread objective, 6,000 ms rollout cap, and exact-endgame threshold six. Arm order alternates by seed parity. Baseline extension SHA-256: `67aa0531d46cd5e04f795dde75e5b302ccb6ef6ebc7d3943e6fdf558d9d1a395`; treatment SHA-256: `8bd3ee56cd46e98e3b520050dbf44bd029d1ee022274e63087117987bdab7c1c`.

## Integrity, stopping, and promotion

Before games, verify seed freshness, the frozen source/binary/runtime, NWL23 asset count, Macondo assets, and registered settings. Stop at the first runtime, timeout, configuration, or integrity failure; retire invoked and uninvoked seeds without retry or replacement. Each game must complete without truncation or turn-limit ending; every helper call must succeed; every search decision must report legal public/rack parity, complete eight-trial depth-two work, zero fallbacks, zero cap hits, and finite root values. For each pair, require equal initial public view, acting rack, and ordered root IDs. Entire move/game trajectories need not match. Do not analyze outcomes unless all 100 pairs pass these gates.

Maximum compute is 36,000 cumulative wall seconds per arm and 57,600 seconds total. A timeout retires the cohort without outcome analysis. Recommend integration only if all integrity checks pass and both the efficiency and strength gates pass. Promotion to champion remains prohibited.
