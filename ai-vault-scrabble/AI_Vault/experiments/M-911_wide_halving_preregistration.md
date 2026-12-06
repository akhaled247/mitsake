# M911 preregistration: adaptive allocation across 24 root moves

**Registered:** 2026-12-01 UTC, before source freeze and before any M911 game invocation.  
**Status:** Exploratory development screen only. It cannot promote or change the champion.

## Motivation and source-backed question

M908 compared uniform allocation at 12x8 and 24x4 under the same 400 ms decision deadline and nominal 96 root trials. The 24x4 arm did not establish a strength gain (paired spread difference -4.6 points/game, 95% CI [-71.3,+62.1]); its broader root set contained all roots seen in 12x8 states, but candidate breadth alone did not meet the strength gates. M907's 12-root paired sequential-halving screen passed its time gate but did not establish a strength gain. The first M909 attempt was stopped before treatment games because its CLI rejected the allocator even though the SearchAgent accepted it; M909 seeds are retired and no M909 outcomes are analyzed. M911 adds a zero-game CLI-choice check to preflight. Those results motivate the distinct question: at the same 24-root support, can staged elimination spend the fixed 96 root-trial budget more effectively than uniform 4-trial sampling?

The implementation reuses Mitsake's existing `wide_paired_sequential_halving` allocator in `mitsake/scrabble_native/src/search.rs`, whose balanced schedule divides `candidate_count * trials` across successive ceil-halving stages and exactly preserves the total budget. For 24 roots and four nominal trials/root, the frozen stage schedule is `[1, 1, 3, 6, 12]` rounds over active-set sizes `[24, 12, 6, 3, 2]`, totaling 96 candidate-world evaluations. M911 expands the accepted configuration from 24x8 to 24x4; it does not alter the allocation algorithm. A focused Rust regression asserts this exact schedule and budget.

This test isolates allocation at equal candidate support and nominal work. It is not evidence that sequential halving is generally superior or that the fixed-world depth-2 score is ground truth.

## Frozen arms

Both arms use the same NWL23 rules/assets, depth-2 spread objective, `equity_score_union` candidate pool, max-score replies, legacy transitions and utility, uniform unseen-rack sampling, exact-endgame threshold 6, 6,000 ms depth-2 cap, 400 ms decision deadline with 100 ms reserve, cooperative root move generation, single Rust search process, KLV2 cache, warm-up, telemetry, and Macondo opponent.

- Control `uniform_24x4_400ms`: up to 24 root candidates, uniform allocation, four depth-2 trials per candidate (96 nominal root trials).
- Treatment `wide_halving_24x4_400ms`: same up to 24 candidates and 96 nominal root trials; paired sequential halving with frozen stage rounds `[1,1,3,6,12]` when 24 legal roots are present.

Only the allocator differs. If the runtime legal root count is below 24, the native balanced schedule uses that actual count and exactly consumes `N*4` trials if not stopped by the common deadline. Actual candidate counts, completed/fallback work, cap hits, and decision wall are reported separately. No source, configuration, lexicon, rules, clock, opponent, or analysis method may change after freeze.

## Matched games and integrity

- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT` through the Linux CGP helper, four simulation threads.
- Rules/assets: WESPA standard scoring and end adjustment, NWL23, same KLV2, binaries, host, and environment.
- Independent unit: 12 fresh clusters, seeds 20297648–20297659. Each arm plays two complete seat-swapped games per seed with initial racks preserved; arm order is counterbalanced by cluster.
- Require identical initial search-rack, opponent-rack, and remaining-bag fingerprints across arms and seat swaps; successful helper calls; no truncations, retries, or replacements.
- Bounds: 1,900 seconds per arm, 3,800 seconds per paired cluster, eight hours total. Stop at the first integrity failure or registered cap. Analyze outcomes only if all 12 clusters pass.

Seeds 20297648–20297659 are reserved in `M-911_seed_reservation.json` and registered in `docs/plan/benchmark-seeds.md`; they were checked against the repository for prior reservation. M908, M909, and M910 seeds and outcomes are not reused.

## Outcomes and decision gates

Primary: paired treatment-minus-control per-cluster mean spread, two-sided 95% Student-t interval and one-sided 95% lower bound. Positive spread favors Mitsake. Secondary: absolute spread, W/D/L, Mitsake decision wall per game and paired log-ratio, full-game wall, Mitsake/Macondo CPU, root counts and visits, completed/fallback trials, cap hits/overruns, null utilities, selected move, endgame solves, and raw-file SHA256 manifest.

All gates are required even to justify an independent fresh confirmation; none promotes production defaults:

1. All 12 clusters pass integrity.
2. Paired spread effect is at least +10 points/game and its one-sided 95% lower bound exceeds zero.
3. Treatment absolute mean spread is at least +8 points/game and its two-sided 95% interval lower endpoint exceeds zero.
4. One-sided 95% upper bound on treatment/control Mitsake thinking-time ratio is below 1.05.
5. Report the completed depth-2 trial-work ratio. If it is below 0.95, any strength screen pass only supports the lower-work package and requires an exact-work follow-up.

No interim outcome inspection, stopping, seed replacement, retuning, reruns, or champion/default changes. Failure of any gate means no promotion. This one-opponent screen on one host cannot establish full-ladder or world-class strength.
