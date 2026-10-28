---
title: EX-210 confirm results
agent_load: optional
---

# EX-210 — 10g confirm results (one-in-bag world enumeration)

**Artifact:** bench-external/EX-210_confirm_20263761_10games.json
**Date:** 2026-10-27 session 111. **Rev:** 5d166e3 (+ working tree)

## Mean spread (95% CI)

**−13.1** (**−71.2** to **+45.0**), 5–0–5 W-D-L, score_rate 0.50

## Gate (prereg EX-210)

**AMBIGUOUS** — CI crosses 0. Do not advance; no default promotion (no adoption criteria met). Same-seed drift again visible (confirm games 1–5 vs SC-RUN: +83/+120, +174/−62, +21/+21, −90/−79, +6/−7), consistent with M-222.

## Diagnostics (confirm JSON)

cap-hit **0.3478** (40/115) — back in the family band after the SC-RUN's 0.50 (M-222 load-noise interpretation confirmed); mean 960 ms/decision; trials full 14322 vs fallback 1830.

## Updated family ledger (rung 13)

| Court | n | Mean (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-182 baseline (lead) | 10 | +15.3 | ambiguous |
| EX-207 equity_select | 10 | −2.8 | ambiguous |
| EX-209 sequential halving | 5+10 | +78.8 / −15.7 | ambiguous |
| EX-210 PEG-1 worlds | 5+10 | −1.4 / **−13.1** | ambiguous |

## Conclusion

Every surgical mechanism (inner-eval family, effort allocation, 1-PEG) lands in the same ≈ **+15 ± 55** band: the EX-182-class court is roughly **even** with `macondo-simming`, and single-mechanism deltas are invisible at 10g given M-222 run noise. The structural gap that Macondo exploits is documented in the M-218 addendum: **≥5-ply sims, up to 100 roots, Stop99 early-stopping, EG/PEG phase routing, and sims that see our true rack** (`UseOppRacksInAnalysis: true`).

## Disposition

- `search_depth2_peg1_worlds` stays **available but not promoted** (engineering parity for rungs 14+; no observed downside; deterministic last-tile play).
- Next big-lever direction (for the next work block): **throughput engineering to enable deeper rollouts under the same wall clock** — Wolges-style lane-cached reply regeneration and packed-KWG movegen are the MIT-borrowable paths; target depth-4+ effective sims. Alternatively, a 20–40g registry panel on the best court (EX-182 or EX-182+PEG-1) to establish the family's true edge before more mechanisms.
- Rung 13 stays **BLOCKED**.
