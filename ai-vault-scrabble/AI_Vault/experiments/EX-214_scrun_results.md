---
title: EX-214 SC-RUN results
agent_load: optional
---

# EX-214 — SC-RUN 5g results (Stop99-lite wide-root screen+confirm)

**Artifact:** `bench-external/EX-214_scrun_20263801_5games.json`
**Date:** 2026-10-27 session 112. **Rev:** 5d166e3 (+ working tree)
**Court:** depth-2, k=100 union pool, trials=6, `search_depth2_stop99` (screen 100 × 1 trial → confirm top-12 × 5), cap 1200 ms

## Mean spread (95% CI)

**−17.6** (**−63.4** to **+28.2**), 2–0–3 W-D-L — not crushed → **10g confirm launched** (`bench-external/EX-214_confirm_20263801_10games.json`). M-222: 5g carries no strength signal.

## Diagnostics (from JSON)

- `search_depth2_stop99: true` echoed; k=100, trials=6 recorded
- cap-hit **0.5714** (32/56), mean **1072 ms/decision**, trials full **7405** vs fallback 32 — the wide-root screen is **clock-stressed** at the 1200 ms cap: over half the decisions degrade mid-allocation (screen trials fall back to legacy depth-1 values). The prereg's 160-eval ceiling holds (~132 full evals/decision), but the cap bites first on this machine.
- Root-truncation hypothesis (sim-optimal root outside the top-12 union pool) remains **unresolved** at this clock: with 57% cap-hit the screen itself is degraded.

## Note

A clean Stop99 test likely needs either a lower screen width (k=50) or a higher cap (1500–1800 ms) — both are prereg-level changes requiring a fresh EX if pursued.
