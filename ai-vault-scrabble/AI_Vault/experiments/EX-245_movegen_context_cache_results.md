# EX-245 results: cached move-generation context

## Disposition

**Exploration stop; no confirm and no rung promotion.** The treatment screen met the preregistered crushed threshold (mean spread ≤ −40), and neither the treatment panel aggregate nor the available timelines recorded the required cache build/reuse counters. The registered performance/fidelity gate therefore failed. EX-245 does not establish a strength effect for the cache.

## Registered screens

| Arm | Seeds | W–D–L | Mean spread (95% CI) | Score rate (95% CI) | Cap hits | Mean search ms/decision | Total wall |
|---|---|---:|---:|---:|---:|---:|---:|
| Cache treatment | 20264591–20264595 | 1–0–4 | −46.8 (−134.67, +41.07) | .20 (−.192, .592) | 30/62 (.484) | 5,337.9 | 1,044.6 s |
| Matched control | 20264596–20264600 | 2–0–3 | −77.6 (−260.55, +105.35) | .40 (−.080, .880) | 28/58 (.483) | 5,382.0 | 696.2 s |

Both arms used depth 2, a 6,000 ms cap, 12 candidates, 64 requested trials, and `equity_score_union`; cache activation was the only treatment difference. The separate five-game blocks are too noisy to estimate a treatment-control effect. Neither screen is promotion evidence. The treatment screen's −46.8 mean crosses the registered −40 stop threshold, so the preregistered confirm and guardrail were not run.

Treatment completed 53,268 full depth-2 trials and 15,148 depth-1 fallbacks. Control completed 51,001 full trials and 12,871 fallbacks. The treatment panel JSON omitted the new context counters; those counters were added to the aggregate code but were absent from this run's game-detail payload. Available treatment replay records also omit them. Replay was stopped during the third game when the Macondo helper grew above 4 GB and made no observable progress; 45 plies covering seeds 20264591 and 20264592 were retained. This is incomplete diagnostic evidence, not a replacement for the panel. No loss-pattern claims are made from those two divergent replay games.

## Verification and limits

- Pre-change full pytest: **458 passed, 1 skipped**.
- Focused Rust cache equivalence/reuse test passed; Rust release tests passed **27/27**; focused depth-2 pytest passed **29/29**; release native build succeeded.
- Final full pytest after the diagnostics aggregation change: **459 passed, 1 skipped in 393.63s**.
- The panel JSON revision was `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so that revision does not include the implementation.
- No strength conclusion, champion change, or rung advancement.

## Seed disposition

Consumed: treatment screen `20264591–20264595` and control screen `20264596–20264600`. Reserved but unused and unavailable for recycling: treatment confirm `20264601–20264610`, control confirm `20264611–20264620`, and guardrail `20264621–20264625`. Register entirely fresh blocks for a new experiment.

## Artifacts and reproduction

- Treatment panel: `bench-external/EX-245_treatment_screen_20264591_5games.json`
- Control panel: `bench-external/EX-245_control_screen_20264596_5games.json`
- Partial treatment replay (two completed games): `traces/EX-245-treatment-screen.jsonl`
- Preregistration and survey: [`EX-245_movegen_context_cache_preregistration.md`](EX-245_movegen_context_cache_preregistration.md), [`M-260_scrabble_lane_context_survey.md`](M-260_scrabble_lane_context_survey.md)

Treatment command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-245 --macondo-opponent macondo-simming --base-seed 20264591 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-movegen-context-cache --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-245_treatment_screen_20264591_5games.json --overwrite
```

The control used the same command with base seed `20264596` and without `--search-depth2-movegen-context-cache`. No commit was made.
