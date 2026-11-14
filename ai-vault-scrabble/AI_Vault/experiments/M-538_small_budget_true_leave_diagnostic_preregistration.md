# M538 preregistration: small inference budgets scored against true leaves

**Date:** 2026-11-13. **Class:** opened-trace posterior mechanism diagnostic; no strength inference.

## Hypothesis

With history restored and state parity proven, Macondo v0.13.9's deterministic leaf-budget inference will assign the true pre-draw opponent leave nonzero posterior mass and positive information lift over the tile-count prior on more than half of a small multi-game discovery cohort. Raising budget from 1 to 5 or 10 may improve lift at additional computation cost; monotonicity is not assumed.

## Frozen cohort and procedure

- From M530 opened traces, choose the first eligible public state in each of game indices 0-4 (distinct seed/game groups): opponent to move, at least five search-seat plays, bag at least 25, and immediately previous search-seat move placed 1-6 tiles. Selection uses only public state and move metadata.
- Reconstruct full legal event histories and matching target CGPs; compute the true previous-move leave only after selection. The hidden current opponent rack is omitted, its tiles remain in the unseen pool, and `UseOppRacksInAnalysis=false`.
- Before each decision require exact board-square/blank, score, on-turn, bag-count, current-rack, and event-count parity. Use pinned Macondo v0.13.9 direct RangeFinder telemetry.
- Run budgets 1, 5, 10 once per position, in ascending order; fixed helper seed per position, one thread, 3s move context, 20s process timeout, 180s total cap. No retries. Record posterior/prior mass on the true leave, LiftBits, measured/imputed status, inferred rack count, InferElapsed, SimCount, move, context status, and process wall.

## Primary mechanism gate

At budget 10, positive `LiftBits` on at least 3/5 game groups, with exact parity and inference attempted on all five. This is exploratory mechanism evidence only. Budget comparisons and posterior lift are descriptive; no strength claim, parameter adoption, or Macondo ranking. Any parity failure invalidates that fixture and stops its calls; any timeout is recorded as a failure, not retried. Do not use these opened traces as independent confirmation.
