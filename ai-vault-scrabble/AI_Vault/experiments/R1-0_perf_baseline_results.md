# R1-0 — Python performance baseline (SC-PERF-1 reference)

**Date:** 2026-10-17  
**Purpose:** Wall-time reference for champion 6×4 search vs heuristic before Rust search cutover. **Not a strength claim.**

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
python scripts/run_strength_panel.py --base-seed 20261601 --games 2 --json-out AI_Vault/experiments/R1-0_perf_baseline_python_20261601_2games.json --overwrite
```

```text
set SCRABBLE_NATIVE=1
python scripts/run_strength_panel.py --base-seed 20261601 --games 2 --json-out AI_Vault/experiments/R1-0_perf_baseline_native_20261601_2games.json --overwrite
```

(PowerShell: `$env:SCRABBLE_NATIVE='1'` before the second command.)

## Artifacts

| Backend | `movegen_backend` | `total_wall_seconds` | JSON |
| --- | --- | --- | --- |
| Python movegen | `python` | **37.972** | `R1-0_perf_baseline_python_20261601_2games.json` |
| Native movegen | `native` | **19.845** | `R1-0_perf_baseline_native_20261601_2games.json` |

Both runs: `git_revision` **4ee5c1e54821204ae6d306fb7bbf45caa061940d**, seeds `20261601`–`20261602`, champion kwargs (6 candidates, 4 trials, `max_score` reply, `legacy` rollout, depth 1, guard on).

## Notes

- Search logic remains Python; native row only accelerates movegen helpers behind `SCRABBLE_NATIVE=1`.
- **10-game prefix:** deferred (optional per `tasks/todo.md` R1-0); use `run_strength_panel.py --games 10` when a longer reference is needed.
- SC-PERF-1 target (post R1-11): 40-game wall ≤ **50%** of the **python** row above at the same `HEAD`.
