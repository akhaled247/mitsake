# EX-233 results: progressive widening of depth-2 roots

## Disposition

EX-233 is **ambiguous** and does not clear rung 13. The registered 20-game confirm mean was **+16.95** with 95% CI **[-33.07, +66.97]**, score rate **0.45** (9–11). The positive mean does not meet the preregistered CI gate. Rung 13 remains blocked; no promotion.

The five-game screen was not crushed: mean **+41.0** (95% CI **[-89.68, +171.68]**), score rate **0.60** (3–2). Screen games were `[-163, +246, -7, +34, +95]`. It correctly triggered the confirm, not a clear.

The preregistered hasty-cgp diagnostic guardrail was mean **+20.60** (95% CI **[-62.47, +103.67]**), score rate **0.60** (3–2), games `[+136, -64, +73, -89, +47]`. It is noisy and did not show a clear non-collapse or significant loss. The confirm and guardrail JSONs are the authoritative strength evidence.

## Confirm diagnostics and forensics

The confirm ran 20 games in **4,962.91 seconds**. There were 239 search decisions, 35 depth-2 cap hits (**0.1464**), 20,306 complete depth-2 trials, and 35 depth-1 fallbacks. Mean search time was **913.76 ms/decision**; 17 exact endgame solves consumed 48.04 seconds across 1,764,213 nodes. Progressive widening exposed all 12 candidates; aggregate root visits were `[6214, 2781, 2411, 1764, 1131, 1277, 1114, 839, 872, 746, 591, 601]`.

The full confirm timeline has 463 turns across all 20 seeds; the guardrail timeline has 122 turns across all 5 seeds. Replay final spreads diverged from the panel on several seeds, including 20264209 (-64 panel, +80 replay), 20264213 (+162, -103), 20264217 (+69, -11), and 20264225 (-194, -194). The panel JSON remains authoritative; these differences show substantial wall-clock replay nondeterminism.

Loss patterns from confirm JSON and timelines:

- Eleven of 20 games were losses; the largest were seed 20264225 (-194), 20264220 (-140), 20264206 (-61), and 20264211 (-58).
- Opponent replays repeatedly found high-scoring plays: e.g. seed 20264225 `ULTIMAS` for 96, seed 20264214 `COINERS` for 91, seed 20264212 `PElVISES` for 90, and seed 20264211 `TOWNSITE` for 88. The timeline does not report tile counts, so these are not asserted to be bingos.
- Replay divergence can reverse the sign of an individual result (for example 20264209 and 20264213), so turn-level examples diagnose likely pressure points but cannot replace panel outcomes.
- Cap-hit fraction fell to 0.1464 in the confirm from EX-223's 0.388, but this did not produce a significant strength gain. Wider-root allocation remains default-off.

The five-game screen was **not crushed**. Mean spread **+41.0** (95% CI **-89.68 to +171.68**), score rate **0.60** (3–2). A screen does not clear rung 13.

| Seed | Panel spread | Replay final spread |
|---:|---:|---:|
| 20264206 | -163 | -68 |
| 20264207 | +246 | +246 |
| 20264208 | -7 | -34 |
| 20264209 | +34 | -117 |
| 20264210 | +95 | +70 |

Screen diagnostics: 56 search decisions, 8 cap hits (**0.1429**), 5,086 complete depth-2 trials, 8 depth-1 fallbacks, mean search time **693.46 ms/decision**, and maximum active roots **12**. Per-game root visit totals aggregate to `[1611, 378, 673, 462, 552, 275, 443, 188, 136, 135, 128, 113]`. One timeline decision used 96 visits with `[1, 3, 42, 31, 9, 3, 1, 1, 1, 2, 1, 1]`, satisfying the 12-root/96-visit cap. Screen total wall time was 1,958.97 seconds.

Replay and panel outcomes differ substantially on seeds 20264206 and 20264209. The panel JSON remains authoritative. The 107-turn replay includes high-scoring opponent plays WHEEPING (88) on 20264206, BAYONETS (80) on 20264208, and PERNODS/KETaINE (76 each) on 20264209. The timeline does not report played tile counts, so these are not classified as bingos.

## Court and intervention

The EX-182 court remained fixed: Rust depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score reply, spread objective, legacy transition, uniform rack model, exact endgame threshold 6, and score-sacrifice guard enabled. The single intervention was `search_depth2_allocator=progressive_widening`: top four roots initially active, one more root exposed per eight total root trials with one forced initial trial, existing PUCT selection among active roots, root cap 12, and total-visit cap 96.

## Reproduction

Screen command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-233 --macondo-opponent macondo-simming --base-seed 20264206 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-allocator progressive_widening --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-233_scrun_20264206_5games.json --overwrite
```

Confirm command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-233 --macondo-opponent macondo-simming --base-seed 20264206 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-allocator progressive_widening --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-233_confirm_20264206_20games.json --overwrite
```

Guardrail command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-233 --macondo-opponent macondo-hasty-cgp --base-seed 20264226 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-allocator progressive_widening --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-233_guardrail_20264226_5games.json --overwrite
```

Timeline artifacts: `experiments/traces/EX-233-screen-timeline.jsonl`, `EX-233-confirm-timeline.jsonl`, and `EX-233-guardrail-timeline.jsonl`. Confirm reconstruction was resumed per seed after an interrupted host session; the final consolidated file has exactly one complete game for every seed 20264206–20264225.

Screen timeline: `experiments/traces/EX-233-screen-timeline.jsonl`, replayed with the same seeds and `--search-depth2-allocator progressive_widening`.

JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this hash does not contain EX-233. Baseline full pytest passed **440 passed, 1 skipped**; post-change full pytest passed **442 passed, 1 skipped in 390.05s**. Rust release build succeeded; Rust unit suite **14 passed**; focused and allocator integration tests passed.

## Provenance

Progressive widening transfer from Rémi Coulom, [*Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search*](https://www.remi-coulom.fr/Amsterdam2007/icgaj.pdf), and Chaslot et al., [*Progressive Strategies for Monte-Carlo Tree Search*](https://project.dke.maastrichtuniversity.nl/games/files/articles/pMCTS.pdf). The four-root start and one-per-eight-trials schedule are original EX-233 choices; no source code or data is copied.
