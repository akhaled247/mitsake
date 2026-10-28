---
title: EX-206 SC-RUN results
agent_load: optional
---

# EX-206 — SC-RUN 5g results (depth-2 inner static-equity, full package)

**Artifact:** bench-external/EX-206_scrun_20263711_5games.json
**Date:** 2026-10-26 session 110. **Rev:** 5d166e3 (+ S-BELIEF-SEARCH-CORE working tree)
**Court:** EX-182 kwargs + `search_depth2_inner_eval=static_equity` (selection AND opp-rack charge)

## Mean spread (95% CI)

**−47.4** (**−121.0** to **+26.2**), 2–0–3 W-D-L, score_rate 0.40

## Gate (prereg EX-206)

**CRUSHED** (mean ≤ −40 on prefix) → **no 10g confirm** on this block; major hypothesis change required.

## Diagnostics (from JSON)

- `search_depth2_inner_eval: static_equity` echoed; knob path active
- depth2 trials full **7335** vs fallback **297** (equity mode ran)
- cap-hit fraction **0.2222** (12/54 decisions), mean 869 ms/decision — equity scoring did NOT blow the clock
- Per-game spreads: −67, +25, −157, −86, +48

## Baseline timeline audit (M-217, same court class, seeds 20263411+)

- `traces/EX-182-baseline-timeline.jsonl` (240 turns, 10 games) + `EX-182-baseline-timeline_inflection_summary.json`
- Note: replay final spreads differ from the EX-182 panel JSON (M-147 replay drift; documented dual-run FAIL). Treat as pattern evidence, not game reproduction. Replay sample mean **+18.2** (consistent with EX-182 +15.3 ambiguous profile).
- Loss patterns: (1) midgame lead loss dominates — 20263418 goes **+85 opening → −36** at late start, 20263411 **+56 → −59** final; (2) two games enter late phase already crushed (20263420 −79, 20263416 −28); (3) cap-hit ~30% of decisions on this court.

## Interpretation

Both components mirror Macondo sim mechanics (selection by static equity; horizon leave charge), yet the package moved the SC-RUN sharply negative vs the EX-182 baseline (+15.3 adjacent block). With 5g SE ±37.6 this is not a precise estimate, but the crushed gate fires. Component attribution unknown from this panel: candidate mechanisms for the drop include (a) full post-draw opp-rack charge over-penalizing relative to our small post-counter leave (asymmetric horizon term), (b) equity reply selection mis-modeling this specific opponent's actual reply distribution (M-208: both max_score 0.0% and max_equity 4.55% match).

## Next (iteration, not confirmation)

- **EX-207** (new block 20263731+): isolate **selection-only** (`equity_select`: equity selection, no opp-rack charge).
- If selection-only also drops → pivot off inner-reply modeling to belief-aware sampling / sequential halving per M-218.
- If selection-only holds ≈ baseline → **EX-208** charge-only (`equity_charge`) to pin the harmful term, then reformulate the charge (pre-draw kept-leave instead of post-draw full rack).
- No rung-13 clear claim; rung 13 remains **BLOCKED**.
