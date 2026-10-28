---
title: EX-207 SC-RUN results
agent_load: optional
---

# EX-207 — SC-RUN 5g results (inner equity selection-only, `equity_select`)

**Artifact:** bench-external/EX-207_scrun_20263731_5games.json
**Date:** 2026-10-26 session 110. **Rev:** 5d166e3 (+ S-BELIEF-SEARCH-CORE working tree)
**Court:** EX-182 kwargs + `search_depth2_inner_eval=equity_select` (reply + counter select by score + leave; NO opp-rack charge)

## Mean spread (95% CI)

**+14.2** (**−57.7** to **+86.1**), 4–0–1 W-D-L, score_rate 0.80

## Gate (prereg EX-207)

NOT crushed (mean > −40) → **10g confirm launched** on `20263731`–`20263740`.

## Component isolation ledger (same court family)

| Panel | Mode | Mean spread | W-L | Gate |
| --- | --- | ---: | --- | --- |
| EX-182 baseline (20263411 block) | score | **+15.3** (−58.7..+89.3) | 4–6 | ambiguous (lead court) |
| EX-206 (20263711 block) | select + charge | **−47.4** (−121.0..+26.2) | 2–3 | **crushed** |
| EX-207 (20263731 block) | select only | **+14.2** (−57.7..+86.1) | 4–1 | not crushed → confirm |

Attribution: the **opponent post-draw rack charge was the harmful term** (Δ ≈ −60 between EX-206 and EX-207, adjacent blocks, same court). Equity-only inner selection is neutral-to-positive vs baseline on 5g.

## Diagnostics (from JSON)

- `search_depth2_inner_eval: equity_select` echoed
- depth2 trials full **7725** vs fallback **475**; cap-hit fraction **0.2258**; mean 910 ms/decision — selection change costs no wall-clock blowup
- Per-game spreads: +75, +5, −114, +9, +96

## Next

- 10g confirm (running): `bench-external/EX-207_confirm_20263731_10games.json`
- If confirm gate = **significant_win** (mean ≥ +8 AND CI lower > 0) → rung 13 clear path + registry confirm on new seeds
- If ambiguous → 20–40g widen on new seeds OR pair with a second mechanism (belief sampling / sequential halving) per M-218
- EX-208 (`equity_charge`, 20263741 block) stays registered but deprioritized: the charge term is now identified as harmful in this form; any future charge reformulation (pre-draw kept-leave only) needs a fresh prereg.
