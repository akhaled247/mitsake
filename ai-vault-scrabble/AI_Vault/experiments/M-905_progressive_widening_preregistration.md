# M905 preregistration: progressive widening under a 400 ms decision budget

**Registered:** 2026-11-30 UTC, before the M905 freeze and before any M905 game invocation.  
**Status:** Fresh development screen. It cannot promote or change the champion.

## Motivation and source diagnosis

M904 tested a cached equity/score-union ranker at 400/500 ms against Macondo v0.13.9 SIMMING. It completed eight paired clusters but failed the absolute strength and package noninferiority gates. Post-screen decision traces show a low-budget search bottleneck: among 758 search decisions, 731 (96.4%) hit the depth-2 cap; 99.6%–100% of recorded root utilities were null across arms; and the uniform union allocator often carried up to 24 roots. Native selection deliberately invalidates a partial uniform round and falls back to the equity top when the deadline interrupts a round (`scrabble_native/src/search.rs`, `uniform_union_selection_counts` and the `uniform_trial_rounds` loop). The M904 reports retain the raw decisions and hashes.

M905 tests the established progressive-widening allocator already implemented and previously screened at a 1,200 ms cap (EX-233). The registered EX-233 schedule starts with four roots, exposes another root per eight completed visits, and caps at twelve active roots / 96 visits. The source-backed method follows Coulom, *Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search* (2007), and Chaslot et al., *Progressive Strategies for Monte-Carlo Tree Search* (2008). EX-233 was inconclusive at its higher budget; M905 is a new low-budget transfer test, not a retuning or reuse of its seeds.

## Single intervention

Compare the existing uniform allocator with `progressive_widening`. Both arms use cached equity rank keys, candidate parameter 12, eight trials, the `equity_score_union` pool, depth-2 spread objective, max-score replies, legacy transition/utility, uniform unseen-rack draws, exact endgame threshold 6, 6,000 ms depth-2 cap, 400 ms total decision deadline with 100 ms reserve, cooperative root move generation, and the same native warm-up and diagnostics.

The only configured change is `search_depth2_allocator` (`uniform` vs `progressive_widening`). By existing source behavior, uniform can retain the full equity/score union (up to 24 roots); non-uniform allocators freeze the root list at the requested 12. The progressive arm uses the existing fixed EX-233 schedule and 96-visit cap. No new tuning parameter is introduced.

## Matched game design

- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT` through the Linux CGP helper, four simulation threads.
- Mitsake: one search process, Rust backend, current frozen source and native extension.
- Rules/assets: WESPA standard scoring and end adjustment; NWL23; same local KLV2; same hardware, executable, helper, lexicon, and environment for both arms.
- Independent unit: 12 fresh seed clusters, 20297528–20297539. Each arm plays two complete games per seed with racks and starting seats swapped. The runner randomizes/counterbalances arm order by cluster.
- Each cluster must have matching initial search-rack, opponent-rack, and remaining-bag fingerprints across arms and seat swaps. Every helper call must return successfully; no truncated games or retries.
- Resource bounds: 1,900 seconds per arm, 3,800 seconds per paired cluster, eight hours total. Stop at the first integrity failure or registered cap. All 12 clusters must pass integrity for analysis; otherwise retire the block without looking at outcomes.

## Outcomes and analysis

Primary: per-cluster mean Mitsake spread (average of the two seat-swapped games), with treatment minus control mean, two-sided 95% Student-t interval, and one-sided 95% lower bound. Positive spread favors Mitsake.

Secondary: each arm's absolute mean spread and two-sided 95% t interval; W/D/L; total Mitsake decision wall time per game and its paired cluster log-ratio with geometric mean and one-sided 95% upper bound; full-game wall time; Mitsake CPU; Macondo helper wall/CPU; full/fallback depth-2 trials, cap hits, deadline overruns, exact solves/nodes; root count/visits, completed utility means, and selected-root diagnostics. Report all cluster values and a SHA256 manifest.

Screen gates (all required to justify an independent larger confirmation; none authorize promotion):

1. All 12 clusters pass integrity.
2. Progressive-widening treatment improves paired spread by at least 10 points/game on average and the one-sided 95% lower bound is above zero.
3. Treatment absolute mean spread is at least +8 and its two-sided 95% lower endpoint is above zero.
4. The one-sided 95% upper bound on the treatment/control Mitsake thinking-time ratio is below 1.05.

No interim score inspection, stopping, seed replacement, retuning, reruns, or champion/default change. If gates fail, do not promote. This screen only compares the two arms against Macondo on this host and cannot establish full-ladder strength or world-class status.
