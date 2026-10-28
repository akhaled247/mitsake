---
title: EX-215 SC-RUN results
agent_load: optional
---

# EX-215 — SC-RUN 5g (stochastic top-K equity reply)

**Artifact:** `bench-external/EX-215_scrun_20263811_5games.json`
**Date:** 2026-10-27. **Rev:** 5d166e3 (+ working tree)
**Court:** EX-182 kwargs + `search_depth2_reply_topk=4`, `search_depth2_reply_tau=10.0`

## Mean spread (95% CI)

**−31.6** (**−176.9** to **+113.7**), 2–0–3 W-D-L

## Gate

NOT crushed (mean > −40) → **10g confirm launched** on `20263811`–`20263820`. M-222: this 5g number is not a strength claim.

## Diagnostics

- `search_depth2_reply_topk: 4`, `search_depth2_reply_tau: 10.0` echoed
- cap-hit **0.4035** (23/57), mean **1151.5 ms/decision** — top-K equity scans cost extra wall vs the frozen EX-182 court
- trials full **6824** vs fallback **1464**
- Per-game spreads: +179, −25, +69, −141, −240
