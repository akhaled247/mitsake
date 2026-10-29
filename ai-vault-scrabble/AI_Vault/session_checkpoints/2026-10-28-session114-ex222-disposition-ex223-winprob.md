---
title: Session 114 - EX-222 disposition and EX-223 win probability
agent_load: default
---

# Session 114 - EX-222 close, EX-223 start

**Date:** 2026-10-28. **Initiative:** `NWL23-MACONDO-ELITE`. **Phase:** `S-BELIEF-SEARCH-CORE`. **Rev at bootstrap:** `cdac583`.

## EX-222 governance

Panels were recorded at git `a330ea3` and committed in `cdac583`. They were not re-run.

- SC-RUN seeds `20263901`–`20263905`: mean **−7.6** (95% CI **−91.6 to +76.4**), score rate **0.40**, 2–0–3. Not crushed.
- Confirm seeds `20263901`–`20263920`: mean **+5.2** (95% CI **−28.5 to +38.9**), score rate **0.55**, 11–0–9. **Ambiguous.** No promotion.
- Guardrail vs `macondo-hasty-cgp` seeds `20263931`–`20263935`: mean **−32.0** (95% CI **−124.5 to +60.5**), score rate 0.40. Diagnostic only.
- Pre-EX-223 pytest on `cdac583`: **425 passed, 1 skipped** in 604.88s. `maturin develop --release` succeeded again after the EX-223 Rust change.
- Timeline: `experiments/traces/EX-222-SCRUN-timeline.jsonl` (119 turns, 5 games). Worst swings are opponent bingos (`COLLAGES`, `ASsEGAI`, `sNOWIER`, `SCARFED`, `CANOPIES`), not cap-hits or exact solves.
- Results: `experiments/EX-222_observed_play_rack_posterior_results.md`.
- Posterior mean ESS about 140/256. The likelihood does not concentrate. Default stays uniform.

## EX-223

Macondo `WinningPlay` sorts by mean win probability (GPL mechanism only; no `winpct.csv` copied). EX-223 ranks the existing depth-2 legacy values by a fixed normal cdf. Prereg: `experiments/EX-223_depth2_win_prob_preregistration.md`. Constants: sigma `max(12, 18+8*sqrt(n))`, tempo 8, saturation 0.005. Default stays `spread`.

Full pytest after the change: **427 passed, 1 skipped**. Rust `paired_world_tests` passed. `maturin develop --release` succeeded.

- Aborted block `20263936`–`20263940`: no JSON. Macondo 1200s timeout while pytest shared the CPU. Not a strength result.
- Screen `20263961`–`20263965`: mean **+93.4** (95% CI **+32.1 to +154.7**), score rate **1.00**, 5–0. Not crushed. Not a clear.
- Confirm `20263961`–`20263980`: mean **−10.5** (95% CI **−48.9 to +27.9**), score rate **0.35**, 7–13. **Ambiguous.** No promotion.
- Results: `experiments/EX-223_win_prob_results.md`.
- One confirm replay: `experiments/traces/EX-223-seed80-timeline.jsonl`. Final −117 versus the panel −149. Opponent bingos `OUTLOVES`, `ABRADERs`, `GUNMETAL`.

## Routing

Rung 13 remains **BLOCKED**. Do not retune the win-probability constants. Next fresh seeds start at `20263981`. Guardrail block `20263956`–`20263960` is still unused.
