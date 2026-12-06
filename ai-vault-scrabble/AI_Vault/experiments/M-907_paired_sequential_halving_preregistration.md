# M907 preregistration: paired sequential halving at a 400 ms decision budget

**Registered:** 2026-11-30 UTC, before M907 freeze and before any M907 game invocation.  
**Status:** Fresh development screen. It cannot promote or change the champion.

## Motivation and source-backed method

M905 completed 12 valid matched clusters but failed every strength and time promotion screen. Progressive widening reduced root candidates from 17.6 to 12 per decision and reduced null root utilities from 99.4% to 32.2%, yet its spread was 27.5 points/game lower than uniform and its mean thinking time was 3.3% higher. In one identical real position, progressive widening produced a 30-point move with a 30.14 utility estimate after 16 trials, while uniform fell back to the 21-point equity-ranked move because all utilities were null. That single-game trajectory does not prove which move was better. See `M-905/real_position_diagnosis.md`.

M907 evaluates the existing `paired_sequential_halving` implementation against uniform allocation on identical, fixed 12-move support. The Rust source uses the same sampled opponent rack for every surviving candidate within a round, then removes half the candidates by observed mean. This is a fixed-budget best-arm identification method (Karnin, Koren & Somekh, 2013, “Almost Optimal Exploration in Multi-Armed Bandits,” ICML); M907 tests its transfer to real Scrabble play at a low decision cap. Source loci: `mitsake/scrabble_native/src/search.rs`, `equal_budget_halving_rounds`, `balanced_equal_budget_halving_schedule`, and the `paired_sequential_halving` loop in `search_choose_depth2`.

## Single intervention

Both arms use cached equity rank keys, 12 candidates from the `equity_score_union` pool, eight depth-2 trials per candidate as the nominal budget, the depth-2 spread objective, max-score replies, legacy transition/utility, uniform unseen-rack draws, exact endgame threshold 6, a 6,000 ms depth-2 cap, a 400 ms total decision deadline with 100 ms reserve, cooperative root move generation, and identical warm-up and telemetry. Both allocators use the same top-12 equity-ranked support; when fewer legal roots exist, both use the same smaller runtime support.

The only configured change is `search_depth2_allocator`: `uniform_fixed12` versus `paired_sequential_halving`. The configured support is capped at 12 roots, with eight depth-2 trials per available root as the nominal work budget. Runtime legal-root counts can be below 12. The corrected sequential-halving allocator derives stages from that actual count. It uses equal per-stage work when every stage divides the total budget exactly; otherwise it uses a positive-integer balanced schedule that consumes exactly k×8 trials across stages. It uses common sampled opponent racks across surviving roots within each stage. Both arms may hit the shared 400 ms deadline before consuming 96 trials; such outcomes are part of the treatment, not an integrity failure. No source, default, or timing parameter is tuned during the run.

## Matched game design

- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT` through the Linux CGP helper, four simulation threads.
- Mitsake: one Rust search process.
- Rules/assets: WESPA standard scoring and end adjustment; NWL23; same local KLV2, binaries, hardware, and environment.
- Independent unit: 12 fresh clusters, seeds 20297600–20297611. Each arm plays two complete seat-swapped games per seed with racks preserved. Arm order is counterbalanced by cluster.
- Require matching initial search-rack, opponent-rack, and remaining-bag fingerprints across arms and seat swaps. All helper calls must return successfully; no truncated games or retries.
- Bounds: 1,900 seconds per arm, 3,800 seconds per paired cluster, eight hours total. Stop at the first integrity failure or registered cap. Analyze outcomes only if all 12 clusters pass integrity.

## Outcomes and one-shot analysis

Primary: per-cluster mean Mitsake spread and paired treatment-minus-control effect, with a two-sided 95% Student-t interval and one-sided 95% lower bound. Positive spread favors Mitsake.

Secondary: each arm’s absolute spread and two-sided 95% interval; W/D/L; total Mitsake decision wall time per game and paired cluster log-ratio with geometric mean and one-sided 95% upper bound; full-game wall time; Mitsake CPU; Macondo helper wall/CPU; complete/fallback depth-2 trials, cap hits, overruns, exact solves/nodes, root counts/visits, completed utilities, chosen-root diagnostics, and raw-file SHA256 manifest.

All gates are required even to justify an independent larger confirmation; none authorizes promotion:

1. All 12 clusters pass integrity.
2. Paired spread effect is at least +10 points/game and its one-sided 95% lower bound exceeds zero.
3. Treatment absolute mean spread is at least +8 points/game and its two-sided 95% CI lower endpoint exceeds zero.
4. The one-sided 95% upper bound on treatment/control Mitsake thinking-time ratio is below 1.05.

No interim outcome inspection, stopping, seed replacement, retuning, reruns, or champion/default change. Failure of any gate means no promotion. This one-opponent screen cannot establish full-ladder or world-class strength.


## Correction history

M906 stopped at its first integrity failure and its outcomes remain unanalyzed. The failed M906 treatment process panicked when a decision had fewer runtime candidates than the configured maximum. M907 uses the corrected runtime-count scheduler and regression-tested source, a new source freeze, and the fresh seeds 20297600–20297611. No M906 seed or outcome is reused. The present comparison remains exploratory and cannot authorize promotion.
