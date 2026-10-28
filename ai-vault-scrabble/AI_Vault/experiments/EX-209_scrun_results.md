---
title: EX-209 SC-RUN results
agent_load: optional
---

# EX-209 — SC-RUN 5g results (depth-2 sequential halving)

**Artifact:** bench-external/EX-209_scrun_20263751_5games.json
**Date:** 2026-10-26 session 110. **Rev:** 5d166e3 (+ S-BELIEF-SEARCH-CORE working tree)
**Court:** EX-182 kwargs + `search_depth2_sequential_halving` (inner eval default `score`)

## Mean spread (95% CI)

**+78.8** (**+18.0** to **+139.6**), 4–0–1 W-D-L, score_rate 0.80

## Gate (prereg EX-209)

NOT crushed → **10g confirm launched** (`bench-external/EX-209_confirm_20263751_10games.json`).
Note: this is the **first simming panel in the initiative with 5g CI lower > 0** (EX-196's optimistic 5g was +115.6 but CI −21.7..+252.9, tail-driven). No clear claim until the 10g confirm gate.

## Diagnostics (from JSON) — mechanism worked as predicted

- `search_depth2_sequential_halving: true` echoed
- cap-hit fraction **0.2615** (17/65) vs 0.3417 (EX-207 10g) — fewer decisions degraded
- mean **806 ms/decision** vs 1036 (EX-207) — SH finishes decisions faster under the same cap
- depth2 trials full **7164** vs fallback **228** (97% full-quality vs 90%)
- Per-game spreads: +47, −23, +103, +159, +108 — no single tail win carrying the mean

## Family ledger (rung 13)

| Court | n | Mean (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-182 baseline | 10 | +15.3 (−58.7..+89.3) | ambiguous — lead court |
| EX-206 select+charge | 5 | −47.4 | crushed |
| EX-207 select-only | 10 | −2.8 (−62.4..+56.8) | ambiguous |
| **EX-209 SH** | **5** | **+78.8 (+18.0..+139.6)** | not crushed → confirm running |

## Next

10g confirm on `20263751`–`20263760` decides: significant_win (mean ≥ +8 AND CI lower > 0) → registry confirm on new seeds → rung 13 clear; ambiguous → widen; loss → iterate. Timeline replay for the winning court after the confirm (script needs no changes — knob is agent-level via env? no: timeline COURT uses ex182_search_agent; extension queued for the winning court).
