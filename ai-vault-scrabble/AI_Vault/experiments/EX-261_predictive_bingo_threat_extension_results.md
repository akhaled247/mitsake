# EX-261 results — predictive bingo-threat extension

**Disposition:** Crushed treatment screen; no control, confirm, or guardrail run. No promotion. Rung 13 remains blocked.

## Preregistration and implementation record

EX-261 tested one new selective extension: after the simulated opponent reply and refill, extend a sampled world only when that rack has a legal seven-tile bingo on the resulting board, then simulate our next move and the opponent's response. Treatment and control were preregistered at 12 roots, 48 requested trials, `equity_score_union`, `uniform_total`, the EX-259 draw-conditioned 128-particle model, spread objective, and a 6,000ms configured decision budget. Only treatment enables the extension. Formal promotion remains frozen on EX-182.

The first two launches failed before completing a game, each during opening-turn court validation, with no JSON produced. Their abandoned seed blocks and the final fresh registration are documented in [benchmark-seeds.md](../../../docs/plan/benchmark-seeds.md) and the [EX-261 preregistration](EX-261_predictive_bingo_threat_extension_preregistration.md). The final treatment screen started only after an opening-prior integration test, Rust release tests, maturin release build, and full Python suite passed.

## Final treatment screen

| Arm | Seeds | Record | Mean spread | 95% CI | Score rate | Wall time |
|---|---:|---:|---:|---:|---:|---:|
| Predictive bingo-threat treatment | 20265376–20265380 | 2–3 | −40.8 | −102.39 to +20.79 | .40 | 717.4s |

The preregistered screen rule stops at mean spread `<= −40` or score rate `<= .15`. The mean is −40.8, so the treatment is **crushed**. The matched-control screen was not run; neither confirm nor the conditional hasty guardrail was run. Those final registered blocks remain unused and retired for this package. The five-game screen does not clear a rung.

Exact panel command (run from `mitsake`, PowerShell):

```powershell
$env:VIRTUAL_ENV = 'C:\GitHub\scrabble\ai-vault-scrabble\.venv'
$env:SCRABBLE_ENGINE = 'rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = '1200'
$env:PYTHONUNBUFFERED = '1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py `
  --experiment-id EX-261 `
  --macondo-opponent macondo-simming `
  --base-seed 20265376 --games 5 `
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 `
  --search-candidates 12 --search-trials 48 `
  --search-candidate-pool equity_score_union `
  --search-opponent-rack-model draw_conditioned_observed_play `
  --search-depth2-objective spread --search-depth2-transition legacy `
  --search-depth2-allocator uniform_total `
  --search-bingo-threat-extension `
  --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-261_treatment_screen_20265376_5games.json `
  --overwrite
```

## Compute, belief, and extension diagnostics

The panel completed all five games without truncation. Mitsake used 349.249s across 57 decisions, **6,127ms per decision on average**, 127ms (2.1%) above the configured 6,000ms allowance. The decision cap was hit on 53/57 decisions (0.9298). There were 735 full depth-2 trials and 53 depth-1 fallback trials. Effective-cap p50/p90/max were 4,150/4,415/6,000ms.

The draw-conditioned update had 50 full 128-particle updates out of 52 eligible updates (96.15%), above the preregistered 90% gate. Inference took 104.625s total; the 52 updates contained 6,611 valid particles, with mean ESS about 106.0. Five first-turn updates fell back because no previous opponent action existed. The harness does not expose Macondo's actual CPU use.

Threat metrics are derived from the required same-seed replay because the current panel JSON projection omits the new counters. Across its 60 replayed search decisions and 910 trigger checks, 51 sampled threats were found and extended (29 decisions had at least one extension); 10 lines were followed by a move that removed all legal bingos, and 34 extended opponent replies used seven tiles. The replay JSONL does not include a distinct count of extensions interrupted after triggering, so the exact incomplete-extension count is unavailable. The panel's high overall cap-hit rate makes that telemetry gap material; future panels need the counter in the panel JSON projection.

## Same-seed replay and loss patterns

All five completed games were replayed with the treatment court in [the EX-261 timeline JSONL](traces/EX-261-treatment-screen-20265376.jsonl) (122 turns):

| Seed | Live panel spread | Replay spread | Replay minus live |
|---:|---:|---:|---:|
| 20265376 | −120 | +14 | +134 |
| 20265377 | −77 | −40 | +37 |
| 20265378 | −74 | −75 | −1 |
| 20265379 | +37 | −59 | −96 |
| 20265380 | +30 | −33 | −63 |

No game replayed to the same final spread; mean absolute divergence was 66.2 points and median divergence was 63. This reflects the wall-clock-sensitive decision budget and both-seat simulation behavior; the replay is forensic context, not a replacement for live results.

Three of five live games were losses. The losing sequences included repeated opponent high-score plays: seed 20265376 lost by 120 after `BIVaLENT` for 76 and `CITRATES` for 64; seed 20265377 lost by 77 after a 72-point opening `MEScALS` and later plays for 52 and 60; seed 20265378 lost by 74 after `WENDIGOS` for 87 and `dEADENER` for 80. Score alone does not prove each play used all seven tiles. The mechanism found a legal bingo threat in 51 sampled lines, but most such lines did not end with our move removing all bingo options.

## Code and reproducibility

The panel JSON reports git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The working tree was dirty, so this is the repository HEAD identifier and does not capture the uncommitted EX-261 implementation. The artifact is [`EX-261_treatment_screen_20265376_5games.json`](bench-external/EX-261_treatment_screen_20265376_5games.json). No source code or data tables were copied from the cited works.

## Decision

Reject the extension for the current champion path. It was crushed at screen, consumed nearly the entire compute allowance, and showed a 0.93 cap-hit fraction. Do not adjust the trigger threshold or cap in response to this result. The next package must use a different mechanism and include panel-level incomplete-extension and trigger metrics before running any strength panel.
