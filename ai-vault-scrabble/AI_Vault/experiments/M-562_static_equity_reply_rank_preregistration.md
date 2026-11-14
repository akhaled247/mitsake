# M562 preregistration: static-equity versus score ranking of Macondo replies

**Date:** 2026-11-13. **Class:** independent fresh-cohort opponent-policy diagnostic; not a strength panel.

## Motivation and falsifiable hypothesis

M561 found material immediate-score regret for a max-score reply proxy on fresh Macondo SIMMING_BOT replies. In its secondary descriptor, actual plays had a high rank under Mitsake's static-equity function. M562 tests this mechanism prospectively on new seeds.

**Hypothesis:** among legal plays available from the actual Macondo rack, Macondo's selected play ranks higher by Mitsake static equity than by immediate score. The predicted difference is a positive within-turn rank shift that generalizes to fresh games. This tests whether a leave-aware value proxy better describes Macondo's choices; it does not establish strategic optimality or improve Mitsake strength.

## Frozen collection

- Collect 20 fresh NWL23 games, seeds 20269758-20269777, against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Use the frozen EX-182 settings: Rust, depth 2, 1200ms rollout cap, 12 candidates, 8 trials, `equity_score_union`, `max_score` reply evaluation, legacy rollout utility. Macondo context 6 seconds, one thread, pinned helper/data/lexicon, same deterministic master-seed policy as M561.
- Enable post-choice telemetry for the actual Macondo rack only. Do not expose it to Mitsake. Save turn JSONL and panel JSON. Do not retry or replace seeds; stop collection after the first Macondo panic, timeout, or the frozen 3,600-second cap. A partial cohort is usable only if it meets the minimum below.
- Analyze only complete games in the contiguous seed prefix. Do not inspect game outcome/spread as a research metric.

## Primary metric and analysis

For every legal Macondo play reconstructed from its board transition and true rack, calculate the tie-inclusive percentile rank of the actual play's immediate score among all legal plays, and separately the percentile rank of its Mitsake static equity (`equity(board, rack, move)`). Define the within-turn difference as `equity_rank - score_rank`. Average these differences within each complete game, then report the unweighted mean across games and a 20,000-replicate game-cluster bootstrap 95% interval (seed 562). Exchanges are excluded from the primary rank comparison and counted in integrity totals.

**Support rule:** the lower 95% game-cluster bound for mean rank difference is greater than +0.05 (a five-percentile-point practical margin).

**Falsification rule:** the upper 95% bound is <=0. The remaining interval is inconclusive. Report mean and median ranks and immediate-score regret descriptively; these do not alter the primary rule.

Minimum feasibility: at least 15 complete games and 200 uniquely reconstructed legal Macondo plays. Do not replace games/seeds if infeasible.

## Integrity gates and limits

Require exact true-rack isolation, legal unique board-delta reconstruction, nonterminal word-score replay, terminal playout settlement separation, valid exchange telemetry, bag/rack transitions, 100-tile conservation, and pinned source/helper/lexicon hashes. Any unexplained transition, rack leak, seed/version mismatch, or integrity failure invalidates the cohort. The analysis amendment mechanism frozen for M561 may be reused verbatim for transition reconstruction; freeze all inputs and the new rank analyzer before computing M562 outcome metrics.

This is an opponent-policy calibration diagnostic against one Macondo configuration. It cannot justify a production reply-model change, a strength claim, or promotion. If supported, the next experiment must compare a frozen leave-aware reply model with max-score on independently collected states and then on the authoritative strength court.
