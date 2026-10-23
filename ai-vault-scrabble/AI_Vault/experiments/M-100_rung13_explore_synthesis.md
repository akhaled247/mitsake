# M-100 — Rung 13 explore synthesis (sessions A–J + EX-187)

**Audience:** owner / next agent  
**Rung 13:** **BLOCKED** (no `significant_win` on preregistered confirm vs `macondo-simming`).

## Panel read (mean spread, 95% CI)

| EX / task | Opponent | n | Mean spread (95% CI) | Gate | Status |
| --- | --- | --- | --- | --- | --- |
| **EX-182** confirm | simming | 10g | **+15.3** (−58.7 to +89.3) | ambiguous | **Lead court** |
| **EX-178** confirm | simming | 10g | **+21.9** (backup) | ambiguous | backup |
| **EX-184** main | simming | 20g | **−20.6** (−68.2 to +27.1) | ambiguous | statistics — high variance |
| **EX-185** SC-RUN | simming | 4g | **+56.8** (+23.8 to +89.7) | significant_win (4g only) | **owner-gated** 10g (**M-103** / EX-189) |
| **EX-186** SC-RUN | simming | 4g | **−29.8** (−154.3 to +94.8) | ambiguous | ms=1500 probe — no 10g |
| **EX-187** SC-RUN | **simming-infer** | 4g | **−34.3** (−94.7 to +26.2) | ambiguous | **diagnostic** only |
| **EX-188** SC-RUN | simming | 4g | **+84.3** (−46.5 to +215.0) | ambiguous | Python + gap gate — not rust court |

## Engineering / audit

| Artifact | Takeaway |
| --- | --- |
| **M-91–M-92** | Rust depth-2 telemetry + pair trials shipped; cap-hit measurable in JSON |
| **M-94 / M-101** | Loss replay pass rate **0.875** vs **0.90** bar — **FAIL**; L1 gen not the primary simming loss story |
| **M-95** | `depth2_equity_gap_max` gate works on fixture; strength unmeasured |
| **M-98** | EG asymmetry: our `solve_exact` vs Macondo negamax / harness NO_EG fallback |
| **M-99** | Offline reply calibration spec — no champion |

## Courts — disposition

| Label | Items |
| --- | --- |
| **Live (panel kwargs)** | **EX-182** lead; **EX-178** backup |
| **Dead / hold** | Bare ms/trials on EX-166 court; **EX-176** trials=12 **HOLD**; depth-1 `level5_mix` alone (EX-164 crushed) |
| **Owner-gated** | **EX-185** → **EX-189** 10g confirm (Python path, 100% cap hits in SC-RUN) |
| **Diagnostic only** | **EX-187** vs infer — do not ladder-clear |

## Recommended next strength probe (M-102)

**Run EX-188 SC-RUN** — single knob `depth2_equity_gap_max=10.0` on frozen **EX-182** court vs `macondo-simming`, seeds `20263481+`.

**Rationale:** EX-187 showed **54.5%** depth-2 cap hits vs infer while EX-184 rust main had **0%** — cap pressure is opponent- and path-dependent. M-95 gate is the only preregistered closeout knob not yet on simming spread. **Caveat:** any non-`None` `depth2_equity_gap_max` **disables rust search** for the whole game (Python depth-2 + selective depth-1); interpret EX-188 as **effort-allocation** probe, not a rust court upgrade.

**Do not run without owner OK:** EX-189 10g (**M-103**).

## Ladder

Rung 13 remains **BLOCKED**; **M-84** N/A. Rungs 14–18 stay archived until `significant_win`.
