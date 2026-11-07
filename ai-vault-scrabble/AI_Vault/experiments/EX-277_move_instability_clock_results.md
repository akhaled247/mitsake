# EX-277 — root move-instability clock results

## Disposition

**No exploration promotion; no confirm or guardrail.** The treatment was not crushed, but its measured search compute was **27.28% below** the flat control, outside the preregistered ±5% matching gate. The five-game paired screen mean was **−50.8** (95% paired t CI **[−193.33, +91.73]**). Conditional paired exploration confirm seeds `20266114-20266133` and hasty guardrail seeds `20266134-20266138` are retired unused. Rung 13 remains blocked; the official EX-182 promotion court is unchanged.

## Registered screens

Both arms used Rust, NWL23 `macondo-simming`, paired seeds `20266109-20266113`, depth 2, 12 `equity_score_union` candidates, 64 requested trials per root, max-score replies, legacy rollout utility/transition, uniform rack sampling and allocation, 6,000ms configured decision cap, exact endgame threshold 6, and the score-sacrifice guard. Treatment used `search_clock_policy=move_stability`; control used `flat`.

| Arm | W-D-L / score rate | Mean spread (95% CI) | Search ms/decision | Median / p90 decision ms | Cap hits | Full / depth-1 fallback trials | Wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Move stability | 3-0-2 / .60 | +9.0 (−64.41, +82.41) | 4,374.144 | 5,693.8 / 6,118.6 | 27/59 (.458) | 29,105 / 27 | 1,077.23s |
| Flat control | 3-1-1 / .70 | +59.8 (−24.01, +143.61) | 6,015.112 | 6,210.4 / 10,141.8 | 33/62 (.532) | 45,466 / 14,566 | 1,857.18s |

Per-decision median and p90 use live `decision_elapsed_ms` for the search-seat move records. Mean search compute uses the panel's search diagnostics. Treatment used 1,640.968ms less search time per decision (−27.28%), so the paired spread estimate is diagnostic rather than a matched-compute strength comparison. Treatment recorded 595 complete stability rounds (10.08 per decision), 161 leader changes, and 15 stable-leader early stops (25.4% of 59 decisions); 27 decisions hit the cap. The configured cap did not guarantee equal realized compute.

Paired treatment-minus-control spread deltas by seed were `−44, −82, +3, +90, −221`, mean **−50.8**, 95% paired t CI **[−193.33, +91.73]**. The screen is not crushed under the registered treatment rule (mean above −40 and score rate above .15), but the compute gate bars the confirm and guardrail.

## Replay and loss observations

All ten completed games were replayed with matching clock-policy flags. Exact search-move agreement on common `(seed, turn, player)` keys was **33/59 (55.9%)** for treatment and **17/58 (29.3%)** for control. Replay final spreads were substantially nondeterministic relative to live panels:

| Seed | Treatment panel / replay | Control panel / replay |
|---:|---:|---:|
| 20266109 | +76 / +82 | +120 / +82 |
| 20266110 | +40 / +39 | +122 / −33 |
| 20266111 | −77 / −130 | −80 / +34 |
| 20266112 | +90 / +40 | 0 / +185 |
| 20266113 | −84 / −84 | +137 / +49 |

Replay is forensic only. Treatment losses included:

- Seed `20266111` (−77): opponent `cEBLINK` 80 and `MILIEUS` 78.
- Seed `20266113` (−84): opponent `SOOtHER` 110 and `EQUATIO` 100; both seven-letter plays were followed by a 79-point `AERATES`.
- Control seed `20266111` (−80): opponent `MILIEUS` 77, `REINKED` 69, and `AEROLIT` 65.
- Control seed `20266112` (draw): opponent `VAPoURS` 82 and `STRIDOR` 73.

These move sequences show large opponent plays in the losses, but they do not establish that the move-instability clock caused the outcomes. Replay divergence reinforces that live panel JSON is authoritative.

## Reproduction and validation

Treatment command:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-277 --macondo-opponent macondo-simming --base-seed 20266109 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-clock-policy move_stability --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-277_move_stability_screen_20266109_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-277_move_stability_screen_20266109_5games_turns.jsonl --overwrite
```

The control used the same command and paths with `--experiment-id EX-277-control`, `--search-clock-policy flat`, and `EX-277_flat_control_screen_20266109_5games` output names. Both screen JSONs report git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so that revision does not contain the implementation.

Focused pre-change baseline: 4 Python tests passed. Before the screen, `cargo fmt -- --check` was made clean, two Rust move-stability unit tests passed, three focused Python tests passed, a Rust native move/diagnostics smoke test passed, and `maturin develop --release` succeeded. The integration smoke reported native stability-round diagnostics. No full pytest was run, as allowed by the owner-approved post-EX-239 policy; quality floors were not weakened.

Replay commands mirrored the corresponding panels through `scripts/game_timeline_replay.py` with `--max-games 5 --rollout-depth 2 --trials 64 --candidates 12 --candidate-pool equity_score_union --ms-cap 6000` and the matching `--search-clock-policy`. Traces are `traces/EX-277_move_stability_replay.jsonl` and `traces/EX-277_flat_control_replay.jsonl`.

## Provenance and seed disposition

The search-time mechanism is an independent adaptation of Stockfish's principal-variation instability time manager; no third-party source was copied. See [M-308 survey](M-308_chess_move_instability_clock_survey.md) and [preregistration](EX-277_move_instability_clock_preregistration.md).

Consumed: paired screen seeds `20266109-20266113`. Retired unused: confirm seeds `20266114-20266133` and guardrail seeds `20266134-20266138`. They must not be recycled. Next fresh strength seed is `20266139`.
