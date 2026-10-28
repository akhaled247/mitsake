---
title: EX-214 confirm results
agent_load: optional
---

# EX-214 — 10g confirm results (Stop99-lite wide-root screen+confirm)

**Artifact:** `bench-external/EX-214_confirm_20263801_10games.json`
**Date:** 2026-10-27 session 112. **Rev:** 5d166e3 (+ working tree)

## Mean spread (95% CI)

**−48.8** (**−102.0** to **+4.4**), 3–0–7 W-D-L, score_rate 0.30

## Gate (prereg EX-214)

**Ambiguous** by the letter (CI upper +4.4 > 0), strongly **loss-leaning** (mean ≤ −8; 3–7). Do not advance. Per prereg: the allocation-design tree is now exhausted — **loop pivots to rollout-model repair or the registry panel**.

## Diagnostics (confirm JSON)

cap-hit **0.438** (53/121), mean 934 ms/decision, trials full 18245 vs fallback 53. The k=100 screen stays clock-stressed; screen trials fall back to depth-1 legacy values in 44% of decisions, degrading exactly the stage that was supposed to test the root-truncation hypothesis.

## Campaign synthesis (S-BELIEF-SEARCH-CORE, EX-206 → EX-214)

| Court family | Best result | Verdict |
| --- | --- | --- |
| EX-182 baseline (k=12, t=8, d=2, uniform) | **+15.3** | **local optimum** — every perturbation is worse |
| Inner-eval variants (EX-206/207) | −2.8 | ≈ baseline at best |
| Effort allocation (SH EX-209, Stop99 EX-214) | −15.7 / **−48.8** | worse under clock stress |
| 1-PEG (EX-210) | −13.1 | neutral; kept as engineering |
| Depth-4 (EX-211/212/213) | −21.8 / −45.4 / −103.6 | falsified with forensics |

**Conclusion:** within this engine generation, the frozen EX-182 court is the strongest configuration; no allocation, inner-policy, or depth perturbation beats it, and the 10g evaluation floor needs a ≥ +40 true edge to clear (M-222). The next strength jump must come from a **rollout-model repair** (opponent reply distribution modeling, per-ply residual rack re-sampling — the two model defects the depth-4 forensics exposed) or from **matching Macondo's information advantage** (its sims see our true rack). Both are new engine-generation work, preregistered fresh.

**Engineering kept (not promoted):** `search_depth2_inner_eval` (4 modes), `search_depth2_sequential_halving`, `search_depth2_peg1_worlds`, `search_rollout_depth=4`, `search_depth2_stop99` — all default-off, gate-green, available for composed courts later.

Rung 13 remains **BLOCKED**.
