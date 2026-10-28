---
title: EX-216 SC-RUN results
agent_load: optional
---

# EX-216 — SC-RUN 5g (uniform top-4 score reply)

**Artifact:** `bench-external/EX-216_scrun_20263841_5games.json`
**Court:** EX-182 + `search_depth2_reply_topk=4` + `search_depth2_reply_score_uniform`

## Mean spread (95% CI)

**−61.0** (**−148.7** to **+26.7**), 1–0–4, score_rate 0.20

## Gate

**CRUSHED** (mean ≤ −40). No 10g confirm. Cap-hit **0.3898** (still clock-stressed). Score-pool uniform reply does not repair the rollout.

## Family

Equity softmax (EX-215, −21.7 ambiguous) and score-uniform (this panel) both fail to beat the frozen EX-182 court. Reply-distribution overlays are closed for this generation.
