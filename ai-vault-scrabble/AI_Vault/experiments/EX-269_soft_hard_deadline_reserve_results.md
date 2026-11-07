# EX-269 results — soft/hard deadline reserve

**Disposition:** timing gate passed, but the treatment screen was crushed. No confirms, guardrail, adoption, or rung promotion. Rung 13 remains blocked. **Date:** 2026-11-04.

## Registered design and runs

EX-269 tested a 250ms reserve for legal-move finalization under a 6,000ms end-to-end decision deadline, retaining EX-268's cooperative root/reply GADDAG cancellation. The treatment's native depth-2 cap was 5,750ms. The control used the same 6,000ms end-to-end deadline and cooperative traversal with no reserve. Both arms used Rust, NWL23 `macondo-simming`, depth 2, 12 candidates, 64 configured trials, `equity_score_union`, max-score replies, legacy transition/utility, uniform rack sampling/allocation, spread objective, and exact endgame threshold 6.

| Arm | Seeds / result | Mean spread (95% CI) | Score rate | Wall time | Mean search time / decision |
|---|---|---:|---:|---:|---:|
| 250ms reserve treatment | `20265736–20265740`, 0–5 | −73.4 (−96.41, −50.39) | 0.00 | 1,586.7s | 5,177.9ms |
| Cooperative no-reserve control | `20265741–20265745`, 3–2 | +43.6 (−44.83, +132.03) | 0.60 | 1,624.9s | 5,172.3ms |

The treatment screen is crushed by both preregistered criteria: mean spread ≤−40 and score rate ≤0.15. The approximate independent-normal treatment-minus-control difference is −117.0 points (95% CI −208.3 to −25.7); this is a diagnostic only because the blocks are unpaired five-game screens. The control's positive mean is also inconclusive and cannot promote a package.

The first control command invocation used an incorrect relative venv path and failed before Python or game setup. No game started; the registered block was retained and run with the corrected path. All five games in each arm then completed without truncation. Panel JSON records dirty-tree HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; this revision does not contain the uncommitted EX-269 implementation.

## Exact panel commands

Treatment:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-269-treatment-screen --macondo-opponent macondo-simming --base-seed 20265736 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-total-decision-deadline-ms 6000 --search-cooperative-movegen-deadline --search-decision-deadline-reserve-ms 250 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 6 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-269_treatment-screen_20265736_5games.json --overwrite --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-269_treatment-screen_20265736.jsonl
```

Control:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-269-control-screen --macondo-opponent macondo-simming --base-seed 20265741 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-total-decision-deadline-ms 6000 --search-cooperative-movegen-deadline --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 6 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-269_control-screen_20265741_5games.json --overwrite --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-269_control-screen_20265741.jsonl
```

## Deadline, search, and correctness diagnostics

| Metric | 250ms reserve | No reserve |
|---|---:|---:|
| Search decisions | 52 | 61 |
| End-to-end decision p50 / p90 / p99 / max | 5,806.9 / 5,859.6 / 6,089.8 / 6,089.8ms | 6,056.1 / 6,091.3 / 6,116.3 / 6,116.3ms |
| Decisions >100ms over 6,000ms | 0/52 (0%) | 3/61 (4.9%) |
| Decisions >6,100ms | 0/52 | 1/61 |
| Maximum overrun beyond 6,000ms | 89.7ms | 116.2ms |
| Depth-2 cap hits | 40/52 (76.9%) | 46/61 (75.4%) |
| Cooperative movegen interruptions | 40 | 46 |
| Full / fallback depth-1 trials | 33,873 / 24,687 | 37,075 / 31,149 |
| Search rollout compute | 269,249.3ms | 315,509.8ms |

The treatment meets its preregistered deadline threshold: zero decisions exceeded 100ms late and p99 was 6,089.8ms (≤6,100ms). The control did not meet that threshold. Both arms completed all games and returned legal moves; no panel truncation or missing-move failure was recorded. Their mean search time was nearly equal, but seed outcomes and trial totals differ, so these small screens do not establish a controlled strength cause for the treatment loss.

## Per-game results and loss patterns

| Seed | Reserve spread | No-reserve spread |
|---:|---:|---:|
| 20265736 / 20265741 | −95 | −24 |
| 20265737 / 20265742 | −66 | −73 |
| 20265738 / 20265743 | −31 | +189 |
| 20265739 / 20265744 | −83 | +81 |
| 20265740 / 20265745 | −92 | +45 |

In the treatment games, the opponent's largest scoring plays were `CONATUs` 124 and `SPIRITE` 74 (seed 20265736); `BLiTZED` 94 and `MATCHER` 66 (20265737); `HISTORI` 140 and `PTERINS` 72 (20265738); `NEOLITH` 94 and `DEMENTI` 76 (20265739); and `NCHANTS` 101 and `AKEBIAS` 74 (20265740). Several were seven-letter plays. The treatment lost all five games; repeated high-scoring opponent plays are a concrete forensic lead, not proof that the 250ms reserve caused the losses.

## Replay and divergence

All ten completed games were replayed with cooperative movegen mirrored; treatment replays also used the 250ms reserve. Because the replay runner refuses appends, each game index has its own JSONL trace.

- Treatment: 110 replay turns versus 105 live turns; 105 turn keys aligned. On 52 aligned search turns, 16 (30.8%) had exact notation agreement. Spread-after-move MAE was 37.85 points.
- Control: 121 replay turns versus 123 live turns; 116 turn keys aligned. On 57 aligned search turns, 22 (38.6%) had exact notation agreement. Spread-after-move MAE was 33.79 points.

Clock-bounded reruns diverge materially, so the live panels are the strength evidence and these replays support only tactical diagnostics.

## Provenance and disposition

- Panel JSON: `bench-external/EX-269_treatment-screen_20265736_5games.json`, `bench-external/EX-269_control-screen_20265741_5games.json`.
- Live traces: `traces/EX-269_treatment-screen_20265736.jsonl`, `traces/EX-269_control-screen_20265741.jsonl`.
- Replay traces: treatment `traces/EX-269-treatment-screen-20265736-replay.jsonl` and `...-game1-replay.jsonl` through `...-game4-replay.jsonl`; control `...-game0-replay.jsonl` through `...-game4-replay.jsonl`.
- EX-269 implementation was Python-only. Release extension build succeeded; full pytest with `SCRABBLE_ENGINE=rust` passed **503 tests, 1 existing skip** before the panels. Focused reserve/cap tests passed 4/4.
- Retire conditional treatment/control confirms `20265746–20265785` and hasty guardrail `20265786–20265790` unused. The treatment and control screen blocks `20265736–20265745` are consumed. No defaults changed; promotion remains frozen on EX-182. Next fresh seed remains `20265791`.
