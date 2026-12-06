# M908 preregistration: uniform root breadth at a fixed decision budget

**Registered:** 2026-12-01 UTC, before M908 freeze and before any M908 game invocation.  
**Status:** Exploratory development screen only. It cannot promote or change the champion.

## Motivation and source-backed question

M907 passed the 400 ms thinking-time screen for paired sequential halving but failed every strength gate against pinned Macondo v0.13.9 SIMMING. Its paired game spread effect was -1.4 points/game (95% t interval [-61.0, +58.2]); a post-hoc fixed-world diagnosis on 65 identical states found nearly equal mean utility for the moves selected by uniform and halving. The allocator therefore is not a sufficient strength intervention by itself.

M908 tests whether Mitsake benefits from considering twice as many equity-ranked root moves while keeping the same nominal number of depth-2 samples and the same per-decision deadline. The treatment preserves the existing uniform allocator, separating candidate breadth from adaptive allocation. This is a root width/depth tradeoff; it is not a claim that deeper or broader search is inherently stronger. M905's progressive-widening screen and M907's paired-halving screen remain separate historical results.

## Frozen arms

Both arms use the same generic `uniform` allocator, `equity_score_union` candidate pool, NWL23, depth-2 spread objective, max-score replies, legacy transitions and utility, uniform unseen-rack sampling, exact-endgame tile threshold 6, 6,000 ms depth-2 cap, 400 ms total decision deadline with 100 ms reserve, cooperative root move generation, single Rust search process, warm-up, and telemetry.

- Control `uniform_12x8_400ms`: 12 root candidates, 8 depth-2 trials each (96 nominal root trials).
- Treatment `uniform_24x4_400ms`: up to 24 root candidates, 4 depth-2 trials each (96 nominal root trials when at least 24 legal roots are available).

The only configured intervention is this breadth/work split. The treatment may perform fewer than 96 trials on states with fewer than 24 legal roots; the control may perform fewer than 96 when fewer than 12 legal roots exist. Both arms retain the same 400 ms deadline. Actual legal root counts, completed depth-2 trials, fallback trials, deadline hits, and thinking time will be reported. Any lower treatment work on low-branching positions is part of the tested package and limits interpretation; no result will be described as an exact-equal-work effect if realized trial counts materially differ.

No default, candidate pool, source, lexicon, clock, or opponent setting may change during the run. M908 uses fresh seeds and a new source freeze; no M907 seeds or outcomes are reused.

## Matched games and integrity

- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT` through the Linux CGP helper, four simulation threads.
- Rules/assets: WESPA standard scoring and end adjustment, NWL23, same KLV2, binaries, host, and environment.
- Independent unit: 12 fresh clusters, seeds 20297612–20297623. Each arm plays two complete seat-swapped games per seed with initial racks preserved. Arm order is counterbalanced by cluster.
- Require identical initial search-rack, opponent-rack, and remaining-bag fingerprints across arms and seat swaps; successful Macondo helper calls; no truncations, retries, or replacements.
- Bounds: 1,900 seconds per arm, 3,800 seconds per paired cluster, eight hours total. Stop at the first integrity failure or registered cap. Analyze outcomes only if all 12 clusters pass integrity.

## Outcomes and decision gates

Primary: per-cluster mean Mitsake spread and paired treatment-minus-control effect, with two-sided 95% Student-t interval and one-sided 95% lower bound. Positive spread favors Mitsake.

Secondary: each arm's absolute spread and interval; W/D/L; Mitsake decision wall time per game and paired cluster log-ratio with geometric mean and one-sided 95% upper bound; full-game wall time; Mitsake and Macondo CPU; root counts and visits; completed/fallback trials; depth-2 cap hits and overruns; null utilities; selected move score and rank; exact endgame solves; raw-file SHA256 manifest. Report realized trial work by arm; do not hide a compute imbalance behind the common deadline.

All gates are required even to justify an independent larger confirmation; none authorizes production promotion:

1. All 12 clusters pass integrity.
2. Paired spread effect is at least +10 points/game and its one-sided 95% lower bound exceeds zero.
3. Treatment absolute mean spread is at least +8 points/game and its two-sided 95% interval lower endpoint exceeds zero.
4. One-sided 95% upper bound on treatment/control Mitsake thinking-time ratio is below 1.05.
5. Report the ratio of total completed depth-2 trials. If it is below 0.95, any strength screen pass only supports the combined wider/lower-work package and requires an exact-work follow-up; it does not isolate candidate breadth.

No interim outcome inspection, stopping, seed replacement, retuning, reruns, or champion/default changes. Failure of any gate means no promotion. This one-opponent screen cannot establish full-ladder or world-class strength.
