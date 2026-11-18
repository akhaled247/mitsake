# M689: native top-K move support with progressive widening

**Date:** 2026-11-16  
**Primary family:** Root candidate generation and action support (streak 1 after the M688 Search streak=2).  
**Secondary family:** Search structure.  
**Class:** Local correctness and decision-time feasibility only; no strength claim.  
**Status:** Preregistered before M689 implementation or fresh fixture use.

**Amendment 01 (2026-11-16, before M689 implementation tests or runtime data):** Source inspection found the native `topk_plays_static_equity` implementation sorts by equity with deterministic GADDAG traversal order for ties; it does not apply Python's secondary `(score, tie_key)` ordering. Preserve the native order as the frozen M689 order. Tier 1 will require legal moves, deterministic repeated output, descending native equity values, and equality (within 1e-9) of the top-K static-equity value sequence against the full Python-ranked legal list. Different move identities are accepted only within a tie at the K boundary; no score/value threshold or runtime gate changes.

## Motivation and hypothesis

M688's six legal choose calls passed hidden-world invariance but missed the unchanged runtime gate: median 1,124ms, p95/max 2,661ms, two calls over 1,200ms, and only 1-10 completed simulations. Its first-root top-four ranking and second-decision support each materialize Python full legal-move lists. The engine already exposes a native top-K static-equity traversal.

**Hypothesis:** Replacing full Python action-list materialization with native top-K static-equity generation, and progressively widening second-decision actions from a frozen pool of at most eight plays plus pass, will reduce public-search decision latency enough to satisfy the existing 950ms internal target and 1,200ms maximum without hidden-world leakage or illegal moves.

## Frozen algorithm

- First root support: native top-four static-equity plays, with the existing deterministic native tie order. If native support is unavailable, fail closed; do not silently use Python for the timed candidate.
- At each second root-player public information state: native top-eight static-equity plays plus pass. The pool is computed once per public observation and is identical across hidden worlds.
- Progressive widening for a second-decision node with N prior visits: active actions `min(pool_size, 1 + floor(sqrt(N)))`, in frozen candidate order. Select the first unvisited active action; otherwise use UCB1 `mean + sqrt(2*ln(N)/visits)` with lowest-index ties. Root first-action support remains all four actions active. Public keys exclude opponent rack and bag order; physical hidden assignments are sampled uniformly from the public unseen multiset.
- Preserve M688's one GreedyAgent reply, two-root-decision rollout reward, 950ms internal choose budget, 1,200ms maximum call ceiling, and 96 simulation maximum. Stop between completed simulations and return the highest-mean root action, or the first top-four action if no simulation completes.
- The control is M688's full-Python action-list construction with the same public MCTS tree, simulation rule, and budgets. This is a component/latency comparison only; do not compare selected actions or score rewards as quality outcomes.

## Correctness and local runtime gates

1. On at least 12 independent deterministic public fixtures, native top-four and top-eight equity-value sequences must match the first four/eight values of the reference full legal list sorted by repository static equity within 1e-9. All returned moves must be legal, and repeated native calls must return the same ordered support. At the K boundary, move identities may differ only within an equal-equity tie; native tie order remains frozen.
2. Test progressive widening at visit counts 0, 1, 4, 9, 16, 25, 36, and 49; active support must follow the registered formula, preserve candidate order, and never exceed the frozen pool. Verify shared public-node statistics merge hidden worlds and hidden determinization is absent from the key.
3. Run 12 fresh local NWL23 RandomAgent states, four opening, four midgame, and four bag-1-to-19. Pair control and treatment on the same public state and fixed scenario seed set. Record latency, simulations, root legal-play count, and worker status only. Require treatment maximum <=1,200ms and p95 <=1,000ms, and median paired latency ratio treatment/control <=0.70. Require zero illegal moves, key leaks, support mismatches, or invariant failures.
4. If any correctness gate fails, do not run timing comparison or reserve external seeds. If runtime gates fail, archive the failure and do not increase the clock or alter top-K/widening values within M689.

## Data separation and limits

Local Tier 1 fixture seeds 6891001-6891012 are correctness only. Runtime source-game seed block 6890001-6890040 is reserved after Tier 1 and used once. Retire both blocks after execution. No M683-M688 roots are reused. No Macondo seed is used. A pass establishes only a faster legal candidate-support mechanism; it does not establish that the top-eight support preserves strategic quality. A later fresh live-match experiment needs its own preregistration and independent seeds.
