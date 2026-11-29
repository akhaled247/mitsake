# Preregistration: fixed decision allowance with root-generation overrun telemetry (2026-11-28)

## Purpose

Continue the local root-support cost audit after the 20297462 profile stopped on Macondo's 5-second helper watchdog. Pinned Macondo v0.13.9 runs `GenerateMoves(100)` before its SIMMING call; move generation does not consume the context. Measure its complete `BestPlay` wall time and completed root work beside Mitsake under the same 2,500ms decision allowance, and explicitly count Macondo overruns. This is a cost diagnostic, not a move-quality or strength comparison.

## Inputs and eligibility

- Source: only public predecision fields from existing M794 control trace `20297461/control/turns.jsonl`; no game outcomes, actual racks, postdecision fields, M821 material, or new game/competition seeds.
- Keep rows with public `bag_count_before + rack_sizes_before[1-player] > 8`, the exact SIMMING dispatch band in the pinned helper configuration. The existing trace has 38 eligible rows. Eligible ordinal 0 is used for a corrected-rack eligibility smoke and excluded from the primary run, leaving 37 unique rows.
- Build inventory-valid synthetic racks by cycling through `AEINRST?BCDFGHJKLMOPQUVWXYZ`, one copy per available tile per pass. Opponent tiles remain hidden and are sampled from the unseen pool.
- Read the configured NWL23 assets only in their authorized local environment. No cloud transfer or official match.

## Frozen engines and budget

- Macondo: `SIMMING_BOT`, pinned v0.13.9, single-thread, 5-ply minimum, normal Stop99. Start a 2,500ms context immediately before `BestPlay`. The helper watchdog is 30 seconds to capture non-interruptible root-generation overruns; any decision above 2,500ms is explicitly counted as over budget. A watchdog timeout above 30 seconds stops the run without retry.
- Mitsake: Rust `equity_score_union`, 12 candidates, 8 trials, depth 2, `depth2_inner_eval=static_equity`, single-thread, 2,500ms total-decision deadline and 50ms legal-move reserve.
- Three paired repetitions per row, alternating engine order. Deterministic internal RNG streams derive from profile row index and repetition only; these are not game seeds. Warm local lexicon/trie initialization before timing.
- Macondo root-work unit: sum of each root's first-ply `CandidateStats.Iterations`, plus root count and ignored roots. Mitsake root-work unit: completed full depth-2 root trials, plus candidate count and depth-1 fallbacks. The work units have different horizons and must not be equated; compare actual decision wall under the common allowance and report root-work counts separately.

## Stops and reporting

Do not retry any row. Stop with a cap-miss disposition if the 30-second watchdog fires or required root telemetry is missing. Report median and total decision wall, over-budget counts, candidate support, completed root work, throughput, and fallback/ignored rates. Do not inspect or compare selected actions. Leave all algorithms, promotion gates, and defaults unchanged.

Smoke artifact: `2026-11-28-root-support-budget-overrun-smoke-20297461.json`.
Primary artifact: `2026-11-28-root-support-budget-overrun-20297461-all37-3rep.json`.

## Resolution (2026-11-28)

The 37-row, three-repetition profile completed 111/111 paired decisions with full root telemetry and no 30-second watchdog misses. Macondo had 100 roots each, median 2,000 first-ply root iterations, median decision wall 2.048s, and 222,700 total first-ply visits; zero calls exceeded 2.5s. Mitsake had 12 candidates, median 96 completed depth-2 trials, median decision wall 0.967s, and 11,563 full trials plus 29 depth-1 fallbacks; two calls exceeded the 2.5s decision allowance (2.612s and 2.713s). Median paired Macondo/Mitsake wall ratio was 2.087. Work counts are not equivalent because the horizons differ (5 vs 2 plies); this is only a local fixed-allowance timing/root-work proxy. Artifact: `2026-11-28-root-support-budget-overrun-20297461-all37-3rep.json`.
