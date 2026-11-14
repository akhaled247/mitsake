# M600 preregistration: union-root balanced cap-fill mechanism screen

**Date:** 2026-11-14. **Class:** fresh five-pair mechanism and harmfulness screen; no strength or rung claim.

## Hypothesis

`equity_score_union` preserves the current broad candidate support but can leave part of the configured rollout budget unused on some positions. `equity_score_union_capfill` will preserve the exact same union root membership and rank order, complete balanced root rounds until the existing rollout deadline, and increase completed work without unbalanced root coverage. This screen tests compute utilization and obvious harm only.

## Frozen design

On five fresh paired NWL23 seeds **20270303 through 20270307**, run two arms against pinned Macondo v0.13.9 `SIMMING_BOT`, 24-second helper timeout, one helper thread:

1. `equity_score_union` control.
2. New `equity_score_union_capfill` treatment, using the same root candidate ranker and ordering as control. Visit roots one at a time in complete rounds until the 1200ms rollout cap; check before each root trial, stop before starting another after the deadline, and score each root using its actual visit count. A single final in-flight cap-crossing trial may be recorded as one fallback, as in M597.

Both arms use the exact EX-182 Rust court: depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials, score-based inner evaluation with max-score reply selection, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, and the existing score-sacrifice guard. No total-decision deadline, reserve, cooperative-movegen override, or other policy difference. Arms run sequentially; no retries/replacements; combined wall cap two hours.

## Correctness and integrity gates

Before collection require focused Python/Rust checks that both pool names produce identical root membership/order on deterministic states; cap-fill returns legal moves, preserves the incumbent, uses actual completed visits as the scoring denominator, balances visits, and reports full/fallback accounting. Rebuild the release extension and freeze source, helper, model, lexicon, and data hashes.

After collection require both arms 5/5 terminal on the exact same seeds, no truncations/helper/log/illegal/court failures, and all frozen hashes matched. No outcome summary unless integrity passes.

## Primary mechanism criteria and harmfulness stop

Compare cap-fill against union. Require (a) total full depth-2 trials divided by total search decisions at least **20% higher**; (b) total `search_rollout_elapsed_ms` divided by total search decisions at least **15% higher**; and (c) median per-record maximum-minus-minimum root visits <=1. Report every cap-hit/fallback record, root range distribution, native call timing, full decision wall, and exact-endgame work.

Five-pair game outcomes are descriptive. Stop this branch as obviously harmful only if cap-fill loses all five paired games and paired mean spread is <= -40. Otherwise a fresh 20-pair strength comparison may be considered if the mechanism gates pass. Do not compute a significance claim, pool prior seed blocks, or change defaults/champion.

## Reproduction

Use the frozen runner/analyzer recorded in `M-600_implementation_freeze.json`. The runner must verify hashes before launching; the analyzer must withhold outcomes until integrity passes.
