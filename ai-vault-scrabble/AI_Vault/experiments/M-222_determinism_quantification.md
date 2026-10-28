---
title: M-222 determinism quantification
agent_load: optional
---

# M-222 — Same-seed run dispersion (from EX-209 paired panels)

**Date:** 2026-10-27. **Sources:** `bench-external/EX-209_scrun_20263751_5games.json` vs `bench-external/EX-209_confirm_20263751_10games.json` (same court, same seeds, back-to-back runs, same machine, rev `5d166e3`).

## Paired same-seed outcomes (seeds 20263751–20263755)

| Seed | SC-RUN spread | Confirm spread | Δ |
| --- | ---: | ---: | ---: |
| 20263751 | +47 | −54 | −101 |
| 20263752 | −23 | +94 | +117 |
| 20263753 | +103 | +23 | −80 |
| 20263754 | +159 | +71 | −88 |
| 20263755 | +108 | −1 | −109 |

Same-seed game-to-game difference: mean **−52.2**, SD **≈ 94**, |Δ| range 80–117. **Same seed, same court, different game.** No correlation between the two runs' outcomes (r ≈ −0.1).

## Attribution (both seats are wall-clock stochastic)

1. **Our side:** depth-2 trial mix flips at the ms-cap boundary (EX-209 confirm: cap-hit 38.7%); each flip changes the sampled-rng consumption and every subsequent ply.
2. **Opponent side:** `SIMMING_BOT` runs time-budgeted MC sims (`MACONDO_CGP_BOT_TIMEOUT_SIM=1200`); its replies differ under machine load. The cgp-bot helper exposes **no iteration-budget mode** (`docs/plan/macondo-cgp-bot.md` — timeout-only contract).

## Consequences for the ladder policy (adopted)

- Per-game spread variance is dominated by **run noise, not seed sampling**: adding seeds does not reduce it; only more games or a bigger true edge tightens the panel CI.
- A 10g panel CI half-width ≈ ±55 cannot resolve a ~+15 true edge (the pooled family estimate). The **significant_win gate at 10g therefore requires a mechanism with a predicted ≥ +40 edge**, or a 20–40g registry panel.
- SC-RUN 5g results are **untrustworthy for strength claims** in either direction (EX-209's +78.8 → −15.7 is the canonical example; EX-196 previously).
- Fixing OUR determinism (trial-count-based budget instead of wall-clock) would halve the noise source but leave the opponent's; it is worthwhile engineering but does NOT unlock the gate alone. Parked behind big-edge mechanisms.

## Decision

Proceed to **big-edge mechanisms only**: EX-210 = 1-PEG-lite (one-in-bag enumerator over `solve_exact`, Macondo's phase-routing parity target) on the EX-182 court. Block `20263761+`.
