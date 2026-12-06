# M912 preregistration: allocator comparison on a true maximum-24 root union

**Registered:** 2026-12-01 11:24 UTC, before source freeze, zero-game preflight, and any M912 game invocation.  
**Status:** Exploratory development screen only. It cannot promote or change the champion.

## Reason for the corrected root cap

The post-analysis audit of M911 found that `equity_score_union` returns the deduplicated union of up to `candidates` equity-ranked moves and up to `candidates` score-ranked moves. Thus M911's `candidates=24` setting allowed as many as 48 roots, contrary to the registered 24-root/96-trial description. M911 is preserved as an exploratory wider-union result and is not confirmatory evidence for a 24-root court. See `M-911/protocol_audit.md`.

M912 corrects the per-ranking width to 12. With the same `equity_score_union` candidate pool, the actual root support is at most 24 distinct moves. At 24 legal roots and four trials per root, the existing balanced wide-halving schedule is `[1,1,3,6,12]` rounds over `[24,12,6,3,2]` active roots, totaling 96 candidate-world trials. When fewer than 24 legal roots exist, both arms allocate against that same runtime support and target `N * 4` total trials. The preregistered primary comparison is the allocator package under a common 400 ms decision deadline; actual root support and completed trial work will be reported.

## Frozen arms

Both arms use NWL23, WESPA standard scoring and end adjustment, pinned Macondo v0.13.9 SIMMING_BOT through the same Linux CGP helper, four Macondo simulation threads, same KLV2, one Mitsake search process, depth-2 spread objective, max-score replies, legacy transitions and utility, uniform unseen-rack sampling, exact-endgame threshold 6, 6,000 ms depth-2 cap, 400 ms total decision deadline with a 100 ms reserve, cooperative root move generation, `equity_score_union` with per-ranking width 12, warm-up, telemetry, and the existing score-sacrifice guard.

- Control `uniform_union24x4_400ms`: uniform allocation, four depth-2 trials per actual union root, at most 24 roots.
- Treatment `wide_halving_union24x4_400ms`: balanced paired sequential halving over the same actual union support; at 24 roots its frozen schedule totals 96 trials.

The allocator is the only intended arm difference. The zero-game preflight must verify the Python and native court, prove the NWL23 synthetic decision has 1–24 roots and consumes exactly four trials/root without fallback or cap hit, and confirm the treatment stage schedule at 24 roots. Root diagnostics in every actual turn must confirm support never exceeds 24. Whenever both arms encounter an identical board/rack/unseen state, their ordered root IDs must match; the common opening state is required to provide at least one such parity check per cluster. Otherwise the cluster fails integrity.

## Matched games, seeds, and integrity

- Independent unit: 12 fresh clusters, seeds 20297660–20297671. Each arm plays two complete seat-swapped games per seed with initial racks preserved; arm order is counterbalanced by cluster.
- Require identical initial search-rack, opponent-rack, and remaining-bag fingerprints across arms and seat swaps; successful helper calls; no truncations, retries, or replacements; and candidate support at or below 24.
- Bounds: 1,900 seconds per arm, 3,800 seconds per paired cluster, eight hours total. Stop on the first integrity failure or registered cap. Analyze outcomes only if all 12 clusters pass.
- Hardware, operating system, Macondo version, threads, lexicon, game rules, clock, source revision, and compute limits are frozen in `M-912/source_freeze.json` before game invocation.

Seeds 20297660–20297671 were verified as a fresh block using the repository seed validator and are registered in `docs/plan/benchmark-seeds.md`. M909–M911 seeds are not reused.

## Outcomes and decision gates

Primary: paired treatment-minus-control per-cluster mean spread, two-sided 95% Student-t interval and one-sided 95% lower bound. Positive spread favors Mitsake. Secondary: absolute spread, W/D/L, Mitsake decision wall per game and paired log-ratio, full-game wall, Mitsake/Macondo CPU, candidate-support counts, completed/fallback trials, cap hits/overruns, selected move, endgame solves, and raw-file SHA256 manifest.

All gates are required even to justify an independent fresh confirmation; none promotes production defaults:

1. All 12 clusters pass integrity, including the actual-root-count cap and initial-position candidate-list parity.
2. Paired spread effect is at least +10 points/game and its one-sided 95% lower bound exceeds zero.
3. Treatment absolute mean spread is at least +8 points/game and its two-sided 95% interval lower endpoint exceeds zero.
4. One-sided 95% upper bound on treatment/control Mitsake thinking-time ratio is below 1.05.
5. Report completed depth-2 trial-work ratio and the actual root-count distribution.

No interim outcome inspection, stopping, seed replacement, retuning, reruns, or champion/default changes. Failure of any gate means no promotion. This one-opponent screen on one host cannot establish full-ladder or world-class strength.
