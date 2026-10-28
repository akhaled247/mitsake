---
title: EX-215 confirm results
agent_load: optional
---

# EX-215 — 10g confirm (stochastic top-K equity reply)

**Artifact:** `bench-external/EX-215_confirm_20263811_10games.json`
**Date:** 2026-10-27. **Rev:** 5d166e3 (+ working tree)
**Court:** EX-182 + `search_depth2_reply_topk=4`, `tau=10`

## Mean spread (95% CI)

**−21.7** (**−102.3** to **+58.9**), 4–0–6 W-D-L, score_rate 0.40

## Gate

**AMBIGUOUS.** Do not advance. Not a significant loss (CI upper > 0). SC-RUN was −31.6 on the same first five seeds and did not reproduce game-by-game (M-222).

## Diagnostics

cap-hit **0.4483** (52/116), mean **1120 ms/decision**, trials full 13348 vs fallback 2660. Top-K static-equity reply generation spends the 1200 ms budget; nearly half of decisions fall back to depth-1. The distribution never gets a clean test at this K.

## Disposition

`search_depth2_reply_topk` stays default-off. A cheaper reply distribution (score-only top-K, no leave scan) would be a new EX, not a retune of these constants. Rung 13 remains **BLOCKED**. Frozen EX-182 (+15.3 ambiguous) is still the best 10g court in the family.
