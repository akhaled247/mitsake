---
title: EX-211 confirm and EX-212 SC-RUN results
agent_load: optional
---

# EX-211 — 10g confirm (depth-4, trials=4) · EX-212 — SC-RUN 5g (depth-4, trials=8)

**Artifacts:** `bench-external/EX-211_confirm_20263771_10games.json` · `bench-external/EX-212_scrun_20263781_5games.json`
**Date:** 2026-10-27 session 111. **Rev:** 5d166e3 (+ working tree)

## Results

| EX | Court | n | Mean (95% CI) | W-D-L | Gate |
| --- | --- | --- | --- | --- | --- |
| EX-211 | depth-4, trials=4 | 10 | **−21.8** (−77.2..+33.6) | 4–1–5 | **ambiguous**, negative-leaning |
| EX-212 | depth-4, trials=8 | 5 | **−45.4** (−169.1..+78.3) | 2–3 | **CRUSHED** (≤ −40) → no confirm per prereg |

Diagnostics: EX-211 confirm ran at **342 ms/decision** (0 cap-hits); EX-212 at 692 ms (0 cap-hits) — the depth-4 court is comfortably inside the clock; wall time is not the limiter.

## Interpretation

Depth-4 with **max-score inner plies is worse than depth-2** (−21.8 / −45.4 vs the +15 family band). Mechanism: greedy inner play compounds over 4 plies — the simulated opponent burns their rack each ply and the simulated counter burns ours, so terminal racks are junk and cumulative greedy score dominates the value. More plies amplify the inner-model error rather than the signal. (M-222: 5g point estimates are noisy; the gate rules, not the point values, drove the EX-212 stop.)

## Depth-4 family disposition

- `search_rollout_depth=4` stays **implemented, rust-native, gate-green** (engineering capability), but **no depth-4 court with max-score inner play will be confirmed**.
- The coherent untested combination is **depth-4 + `search_depth2_inner_eval=equity_select`** — Macondo's actual inner model (static-equity moves at every simulated ply) at 4 plies. That is EX-213 (preregistered, block `20263791+`).
- Rung 13 remains **BLOCKED**. Family ledger: depth-2 courts ≈ +15 ± 55 (ambiguous); depth-4 max-score inner: negative.
