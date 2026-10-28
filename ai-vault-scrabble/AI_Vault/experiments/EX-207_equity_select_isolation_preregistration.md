---
title: EX-207 preregistration
agent_load: optional
---

# EX-207 — depth-2 inner equity selection-only (`equity_select`) vs `macondo-simming`

**Preregistered:** 2026-10-26 (session 110; component isolation for the EX-206 crushed SC-RUN)

## Hypothesis

EX-206 (selection + opp-rack charge) hit the crushed gate (**−47.4**). The two components must be isolated before the mechanism family is abandoned. **EX-207 tests selection only**: inner reply and counter choose by `score + leave(remaining rack)`; the value formula stays EX-182 legacy (`play.score − reply_score + counter_score + leave2`, NO opponent-rack charge).

If Macondo-style inner static-equity selection is the valuable part, this SC-RUN should hold near the EX-182 baseline (positive-leaning mean). If it also collapses, the inner-reply-modeling family is falsified for this opponent and the next mechanism is belief-aware sampling or sequential halving (M-218 list).

## Court

EX-182 frozen kwargs (rust depth-2 @ 1200 ms, k=12, trials=8, `equity_score_union`, legacy utility) + `search_depth2_inner_eval=equity_select`. Opponent `macondo-simming`; `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

SC-RUN 5g: `20263731`–`20263735` (registered). Confirm 10g `20263731`–`20263740` if SC-RUN mean **> −40**.

## Gates

Identical to EX-206 prereg (crushed ≤ −40 or score_rate ≤ 0.15 → no confirm; significant_win needs mean ≥ +8 and CI lower > 0 on a 10g confirm). Comparison anchors: EX-182 baseline **+15.3** (20263411 block), EX-206 **−47.4** (20263711 block).
