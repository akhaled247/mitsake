---
title: EX-209 confirm results
agent_load: optional
---

# EX-209 — 10g confirm results (depth-2 sequential halving)

**Artifact:** bench-external/EX-209_confirm_20263751_10games.json
**Date:** 2026-10-26 session 110. **Rev:** 5d166e3 (+ S-BELIEF-SEARCH-CORE working tree)

## Mean spread (95% CI)

**−15.7** (**−68.5** to **+37.1**), 5–0–5 W-D-L, score_rate 0.50

## Gate (prereg EX-209)

**AMBIGUOUS** — CI crosses 0. Do not advance. Pooled SC-RUN+confirm (15g): mean **+15.8** — the same ~+15 even-match estimate every court in this family produces.

## The 5g→10g collapse (primary finding)

SC-RUN games 1–5 re-ran seeds `20263751`–`20263755` and produced **completely different games** (SC-RUN +47, −23, +103, +159, +108 vs confirm −54, +94, +23, +71, −1). Same-seed re-runs diverge because **both seats are wall-clock nondeterministic**:

1. Our depth-2 trials mix full/fallback trials at the ms-cap boundary — machine timing shifts the trial mix and rng consumption every search ply.
2. `SIMMING_BOT` itself runs time-budgeted Monte Carlo sims (`MACONDO_CGP_BOT_TIMEOUT_SIM`) — its moves differ between runs under load.

Consequence: per-panel variance (spread SD ~85, 10g CI half-width ~±55) is dominated by **harness timing noise, not seed sampling**. No ≤20g panel can resolve a +15-25 true edge; the 10g significant_win gate effectively requires a **≥ +40-50 true edge** or a deterministic harness.

## Family ledger (rung 13, all courts)

| Court | n | Mean (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-178 rust union | 10 | +21.9 | ambiguous |
| EX-182 baseline (lead) | 10 | +15.3 (−58.7..+89.3) | ambiguous |
| EX-200 leave-weight 0.25 | 5 | −5.0 | ambiguous |
| EX-206 select+charge | 5 | −47.4 | crushed |
| EX-207 select-only | 10 | −2.8 (−62.4..+56.8) | ambiguous |
| EX-209 SH | 5+10 | +78.8 then **−15.7** | SC-RUN not reproducible |

## Diagnostics (confirm JSON)

cap-hit **0.3866** (46/119), mean 949 ms/decision, trials full 13771 vs fallback 801. SH speed advantage (806 ms SC-RUN) degraded under the confirm's machine load — SH round structure also time-sensitive.

## Next (blocking science before more mechanisms)

1. **M-222 determinism quantification:** run the SAME court+seed game 2–3× in back-to-back identical shells; measure spread dispersion and cap-hit jitter. If `macondo-cgp-bot` supports an iteration-budget mode (vs timeout), switch the harness to it — check `docs/plan/macondo-cgp-bot.md` and the helper's flags.
2. Any future 10g claim needs either a deterministic opponent harness or a mechanism with a ≥ +40 predicted edge (pre-endgame n-peg solver, inference-style belief — the two M-188 items with claimed large edges upstream).
3. Rung 13 stays **BLOCKED**; no clear claim from this EX.
