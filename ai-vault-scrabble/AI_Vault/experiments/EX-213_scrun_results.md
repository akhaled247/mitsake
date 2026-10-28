---
title: EX-213 SC-RUN results
agent_load: optional
---

# EX-213 — SC-RUN 5g results (depth-4 + equity-select inner moves)

**Artifact:** `bench-external/EX-213_scrun_20263791_5games.json`
**Date:** 2026-10-27 session 111. **Rev:** 5d166e3 (+ working tree)

## Mean spread (95% CI)

**−103.6** (**−174.0** to **−33.2**), 0–0–5 W-D-L, score_rate **0.00**

## Gate (prereg EX-213)

**CRUSHED** (mean ≤ −40 AND score_rate ≤ 0.15) → no confirm. Per prereg: **the depth-4 family closes**.

## Depth-4 family final ledger (all vs `macondo-simming`)

| Court | n | Mean | Gate |
| --- | --- | ---: | --- |
| EX-211 depth-4 max-score inner, trials=4 | 10 | −21.8 | ambiguous, negative-leaning |
| EX-212 depth-4 max-score inner, trials=8 | 5 | −45.4 | crushed |
| EX-213 depth-4 **equity** inner, trials=4 | 5 | **−103.6 (0–5)** | crushed |

Diagnostics: EX-213 ran at **278 ms/decision, 0 cap-hits** — clock is never the limiter on depth-4 courts; the rollout **model** is.

## Interpretation

Both depth-4 inner models lose to simming, and the equity inner model is worst. With a single fixed sampled rack driving 3 consecutive opponent/our plies, the deeper horizon compounds model error faster than it adds information: equity inner play creates a strong simulated opponent holding strong leaves across 3 plies while our simulated counter plays out an increasingly unrealistic line, and the value distribution shifts far below the true outcome. Depth-2 keeps the horizon inside the model's validity; depth-4 does not. This closes the "just go deeper" branch of the hypothesis tree with artifacts.

## Loop state after this EX

- Rung 13 **BLOCKED**. Depth-2 family band ≈ **+15 ± 55** (EX-178/182/207/209/210 pooled), every panel ambiguous; depth-4 family negative/crushed.
- Remaining designs from the ledger: (a) **Stop99-style early stopping + wider roots (~100) on the depth-2 court** (Macondo's actual effort-allocation: many roots, adaptive stopping — unlike SH which narrows to 1 survivor, Macondo keeps ~100 roots and stops adaptively); (b) **20–40g registry panel** on the EX-182 court to pin the band; (c) timeline-script knob passthrough debt.
- No default promotions; no thresholds changed; all floors intact (focused suites green, full gate re-run logged in checkpoint).
