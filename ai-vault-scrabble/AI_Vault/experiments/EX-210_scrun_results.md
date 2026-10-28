---
title: EX-210 SC-RUN results
agent_load: optional
---

# EX-210 — SC-RUN 5g results (one-in-bag world enumeration, `search_depth2_peg1_worlds`)

**Artifact:** bench-external/EX-210_scrun_20263761_5games.json
**Date:** 2026-10-27 session 111. **Rev:** 5d166e3 (+ working tree)
**Court:** EX-182 kwargs + `search_depth2_peg1_worlds` (fires only at bag_count == 1)

## Mean spread (95% CI)

**−1.4** (**−70.6** to **+67.8**), 2–0–3 W-D-L, score_rate 0.40

## Gate (prereg EX-210)

NOT crushed (mean > −40) → **10g confirm launched** (`bench-external/EX-210_confirm_20263761_10games.json`). Per the M-222 policy, this 5g number carries **no strength signal** either way.

## Diagnostics (from JSON)

- `search_depth2_peg1_worlds: true` echoed
- cap-hit **0.50** (30/60), mean **1167 ms/decision** — the highest of the family panels so far; M-222 attributes inter-run timing differences to machine load (EX-207 ran 34% on the same court class). PEG-1 decisions are budget-neutral (8 worlds × 12 candidates = 96 evals = baseline 96 trials); watch the confirm's cap-hit before reading anything into this.
- Per-game spreads: +120, −62, +21, −79, −7

## Notes

- PEG-1 fires only on decisions with exactly one tile in the bag (typically 1–2 per game) — the mechanism is intentionally surgical, targeting the highest-leverage ply of close games.
- If the 10g confirm lands in the family band (~+15 ± 55), the mechanism neither helps nor hurts overall; the decision then becomes whether to KEEP it (deterministic last-tile play, Macondo phase-routing parity for rungs 14+) while stacking the next big-edge mechanism on top.
