---
title: EX-207 confirm results
agent_load: optional
---

# EX-207 — 10g confirm results (inner equity selection-only)

**Artifact:** bench-external/EX-207_confirm_20263731_10games.json
**Date:** 2026-10-26 session 110. **Rev:** 5d166e3 (+ S-BELIEF-SEARCH-CORE working tree)
**Court:** EX-182 kwargs + `search_depth2_inner_eval=equity_select`

## Mean spread (95% CI)

**−2.8** (**−62.4** to **+56.8**), 4–0–6 W-D-L, score_rate 0.40

## Gate (prereg EX-207)

**AMBIGUOUS** — CI crosses 0; not a significant loss (mean > −8), not a win. **Do not advance.** Per S4 rule: widen to 20–40g on new seeds OR change mechanism.

## SC-RUN vs confirm drift note

Games 1–5 re-ran the SC-RUN seeds (20263731–35) and produced different games (SC-RUN +14.2 vs confirm first-5 +14.0 — similar mean, different trajectories), consistent with the documented M-147 replay/determinism gap.

## Diagnostics (from JSON)

- depth2 trials full **14729** vs fallback **1719**; cap-hit fraction **0.3417** (41/120 decisions) — over a third of decisions hit the ms cap mid-loop and degrade to depth-1 legacy trials
- mean **1036 ms/decision** at cap 1200 — the clock is the binding resource, not the model
- Per-game spreads: +21, −93, −96, +72, +166, −34, −83, −76, +131, −36

## Family ledger (rung 13 courts)

| Court | 10g mean (95% CI) | Gate |
| --- | --- | --- |
| EX-182 baseline (20263411) | +15.3 (−58.7..+89.3) | ambiguous — lead court |
| EX-178 (20263351) | +21.9 | ambiguous |
| EX-206 select+charge (20263711, 5g) | −47.4 | crushed |
| EX-207 select-only (20263731) | −2.8 (−62.4..+56.8) | ambiguous |

## Conclusion + next

Inner-reply equity modeling on this court is **not** the rung-13 lever (selection-only ≈ baseline within noise; the charge term actively hurt). The remaining M-218 mechanisms with direct leverage on the diagnostics above: **effort allocation** (34% cap-hit degrades a third of all decisions to depth-1 — sequential halving concentrates the same wall clock on close candidates; MIT-crate pattern) and **belief-aware sampling** for the sampled racks. Next EX: **EX-209 sequential halving** (single intervention, default inner eval), block to be registered. Rung 13 remains **BLOCKED**.
