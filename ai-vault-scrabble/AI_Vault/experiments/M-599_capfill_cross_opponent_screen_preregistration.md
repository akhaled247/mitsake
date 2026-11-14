# M599 preregistration: cap-fill cross-opponent harmfulness screen

**Date:** 2026-11-14. **Class:** fresh five-pair cross-opponent screen. Descriptive only; not a ladder clear or relative-strength confirm.

## Hypothesis

M597 showed cap-fill can use the EX-182 rollout budget more fully; M598 established an absolute significant-win result against `macondo-simming` but left its relative comparison with union inconclusive. M599 tests whether the cap-fill package avoids a large relative loss against a distinct credible Macondo policy, `macondo-level5-prob`, under the same EX-182 settings.

This is a transfer/harmfulness screen. It does not estimate general superiority from five pairs. A non-harmful result only justifies considering a larger, separately preregistered cross-opponent comparison.

## Frozen design

Use five fresh paired NWL23 seeds **20270298 through 20270302**. Control is `equity_score_union`; treatment is `equity4_score8_capfill`. Opponent is pinned Macondo v0.13.9 `macondo-level5-prob`, one helper thread and 24-second helper timeout. Both Mitsake arms use Rust depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials, score-based inner evaluation with max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, and the existing score-sacrifice guard. No total-decision deadline, reserve, cooperative-movegen override, or other search-policy change. Arms run sequentially; no retries/replacements; two-hour combined wall cap.

## Integrity and analysis

Require exact shared seed coverage, 5/5 terminal games per arm, no truncations, helper/log/illegal/court failures, and matching frozen hashes. Analyze outcomes only if integrity passes. Report arm means/95% intervals, W/D/L, all five paired treatment-minus-control spreads, completed trials and actual search/endgame timing. No significance claim or pooling with other seeds.

The only advancement stop is obvious harm: if cap-fill loses all five paired games to union and its paired mean is <= -40 spread points, retire this cross-opponent transfer hypothesis. Otherwise classify outcomes as descriptive and decide whether a fresh 20-pair cross-opponent comparison has sufficient value. No default/champion change.

## Reproduction

Run the frozen M599 two-arm runner after its pre-run source/runtime/data freeze verifies; run its analyzer only after both arms pass integrity.
