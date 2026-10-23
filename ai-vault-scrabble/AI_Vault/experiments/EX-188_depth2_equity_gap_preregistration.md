# EX-188 — EX-182 court + `depth2_equity_gap_max` vs `macondo-simming`

**Preregistered:** 2026-10-22 (session M / M-102; recommended by **M-100**)

## Hypothesis

Skip depth-2 when equity rank-1 clearly leads rank-2 (`gap > 10.0`) to cut cap-hit mass (**M-95**) without changing obvious leaders.

## Court

Frozen **EX-182** except:

| Knob | Value |
| --- | --- |
| `depth2_equity_gap_max` | **10.0** |

**Engine note:** non-`None` gap max **disables rust** rollouts for the match (`SearchAgent._rust_rollout_eligible`) — Python depth-2 with selective depth-1.

## Seeds

SC-RUN: `20263481` … `20263484` (4g). STOP mean ≤ **−40**.

## Environment

```text
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

(Rust engine not used for search when gap max is set; omit `SCRABBLE_ENGINE=rust` or accept Python path.)

## Command

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-188-SCRUN --base-seed 20263481 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-equity-gap-max 10.0 --json-out AI_Vault/experiments/bench-external/EX-188_scrun_20263481_4games.json --overwrite
```
