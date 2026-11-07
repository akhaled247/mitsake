# EX-232 results: incremental cross-mask maintenance

## Disposition

**Ambiguous confirm; no rung advancement.** The 20-game confirm mean was **-2.35** points (95% CI **-44.00 to +39.30**), score rate **0.50** (10–10). It meets neither the significant-win nor significant-loss criterion. The five-game screen was not crushed, so the full confirm was required. Rung 13 remains blocked.

The guardrail was adverse but noisy: mean **-41.0** (95% CI **-155.36 to +73.36**), score rate **0.60** (3–2). Its preregistration specified recording the guardrail but no separate numeric collapse boundary. Treat it as a warning signal; it does not alter the confirm classification.

Screen mean was **+9.2** (95% CI **-78.72 to +97.12**), score rate **0.40** (2–3). It did not clear rung 13.

| Seed | Panel spread | Replay final spread |
|---:|---:|---:|
| 20264181 | -15 | +6 |
| 20264182 | +176 | +140 |
| 20264183 | +19 | +284 |
| 20264184 | -59 | +27 |
| 20264185 | -75 | -57 |

| Seed | Confirm panel spread | Replay final spread |
|---:|---:|---:|
| 20264181 | +61 | +16 |
| 20264182 | -22 | +60 |
| 20264183 | +96 | +121 |
| 20264184 | -59 | -18 |
| 20264185 | -158 | -125 |
| 20264186 | +70 | -68 |
| 20264187 | +23 | +23 |
| 20264188 | -109 | +45 |
| 20264189 | -141 | -120 |
| 20264190 | +48 | +10 |
| 20264191 | +9 | 0 |
| 20264192 | +57 | -93 |
| 20264193 | -127 | +21 |
| 20264194 | -33 | -96 |
| 20264195 | +207 | +11 |
| 20264196 | -67 | -67 |
| 20264197 | -62 | -54 |
| 20264198 | +124 | -128 |
| 20264199 | +54 | +104 |
| 20264200 | -18 | -30 |

| Seed | Guardrail panel spread | Replay final spread |
|---:|---:|---:|
| 20264201 | -108 | +135 |
| 20264202 | +15 | +15 |
| 20264203 | +60 | +60 |
| 20264204 | +66 | +82 |
| 20264205 | -238 | +57 |

Screen diagnostics: 59 decisions, 16 cap hits (**0.2712**), 7,911 complete depth-2 trials, 617 depth-1 fallbacks, 631,890 mask entries updated, and mean search time **924.87 ms/decision**. Screen wall time was 898.57 seconds. Its 116-turn replay diverged substantially on seeds 20264183 (+284 replay versus +19 panel) and 20264184 (+27 versus -59).

Confirm seed spreads were +61, -22, +96, -59, -158, +70, +23, -109, -141, +48, +9, +57, -127, -33, +207, -67, -62, +124, +54, and -18. Diagnostics: 233 decisions, 58 cap hits (**0.2489**), 29,278 complete depth-2 trials, 2,530 depth-1 fallbacks, 2,309,220 mask entries updated, and mean search time **845.99 ms/decision**. Confirm wall time was 4,875.81 seconds. The 468-turn timeline replay ended at +16, +60, +121, -18, -125, -68, +23, +45, -120, +10, 0, -93, +21, -96, +11, -67, -54, -128, +104, and -30. Panel/replay sign reversals include seed 20264193 (-127 panel, +21 replay), seed 20264195 (+207, +11), and seed 20264198 (+124, -128). The panel JSON remains the strength source.

Replay review highlights high-scoring opponent turns on confirm losses: PROMIseD (92) and NATIONAL (67) on seed 20264185; TONLeTS (77) and ERgODIC (74) on seed 20264189; OGHAMIC (94) and DOORyARD (77) on seed 20264196; and DEVOUTLy (86) and TIELESS (75) on seed 20264197. Other large replay-panel divergences occur on seeds 20264188 and 20264193–95. The replay does not expose the number of tiles placed, so these are described as high-scoring plays rather than classified as bingos.

Guardrail diagnostics: 58 decisions, 13 cap hits (**0.2241**), 7,147 complete depth-2 trials, 637 fallbacks, 577,755 mask entries updated, and mean search time **919.87 ms/decision**. Guardrail wall time was 57.23 seconds. Its 119-turn replay ended at +135, +15, +60, +82, and +57, diverging sharply from panel seeds 20264201 (-108) and 20264205 (-238).

## Court and intervention

The EX-182 Rust court was held fixed: depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score reply, spread objective, legacy transition, uniform rack model and allocator, exact endgame threshold 6, and score-sacrifice guard enabled. The single intervention was `search_incremental_cross_masks=true`, which recomputes cross checks only in rows and columns affected by simulated placements.

## Reproduction

Screen command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-232 --macondo-opponent macondo-simming --base-seed 20264181 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-incremental-cross-masks --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-232_scrun_20264181_5games.json --overwrite
```

Confirm command used `--games 20` and wrote `EX-232_confirm_20264181_20games.json`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-232 --macondo-opponent macondo-simming --base-seed 20264181 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-incremental-cross-masks --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-232_confirm_20264181_20games.json --overwrite
```

Guardrail used `--macondo-opponent macondo-hasty-cgp --base-seed 20264201 --games 5` and wrote `EX-232_guardrail_20264201_5games.json` with the same search arguments and `--search-incremental-cross-masks`.

Timelines: `experiments/traces/EX-232-screen-timeline.jsonl`, `EX-232-confirm-timeline.jsonl`, and `EX-232-guardrail-timeline.jsonl`, all replayed on the panel seeds with `--incremental-cross-masks`. Screen replay completed 116 turns, confirm 468 turns, and guardrail 119 turns.

JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this revision does not include the EX-232 implementation. Pre-change full pytest: **439 passed, 1 skipped in 385.80s**. Release `maturin develop --release` succeeded; Rust tests **13 passed**; focused Python tests passed; post-change full pytest: **440 passed, 1 skipped in 383.98s**.

## Provenance

Mechanism transfer from Gordon, [*A Faster Scrabble Move Generation Algorithm*](https://doi.org/10.1002/spe.4380240205), and Appel and Jacobson, [*The World's Fastest Scrabble Program*](https://doi.org/10.1145/42411.42420). The updater is an original optimization; no source code or data tables were copied.
