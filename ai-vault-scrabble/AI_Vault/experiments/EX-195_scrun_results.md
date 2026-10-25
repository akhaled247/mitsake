# EX-195 — SC-RUN results (EX-182 rust @ 2000 ms)

**Prereg:** `EX-195_ex182_ms2000_owner_diagnostic_preregistration.md`  
**Artifact:** `bench-external/EX-195_scrun_20263561_4games.json`  
**Wall:** ~16.1 min (`963.7` s)

## Mean spread (95% CI)

**+63.3** (**−12.3** to **+138.8**)

| W-D-L | Gate |
| --- | --- |
| 3–1–0 | **ambiguous** per `classify_prefix_panel` |

Per-game spreads: **+25**, **+54**, **0**, **+174**.

## Cap-hit vs sweep / EX-194

| Run | Backend | ms cap | Context | `depth2_cap_hit_fraction` |
| --- | --- | ---: | --- | ---: |
| ms sweep | rust | 2000 | 24-decision opening trace | **0.042** |
| **EX-195** | rust | 2000 | 4g simming panel | **0.851** |
| EX-186 | rust | 1500 | 4g simming panel | **0.50** |
| EX-182 SC-RUN | rust | 1200 | 4g simming (prior) | see `EX-182_scrun_20263411_4games.json` |
| EX-194 | Python `level5_mix` | 2000 | 4g simming panel | **0.979** |

Full-game simming at 2000 ms is **far** cap-heavier than the fixed opening trace at the same cap; still **much** lower cap-hit than EX-185/EX-194 Python path at 2000 ms.

## Notes

Owner diagnostic only — no champion or ladder claims.
