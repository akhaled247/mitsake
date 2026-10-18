# R1-25 — SC-PERF-1 re-run (Phase 2, Rust exact)

**Date:** 2026-10-17  
**git_revision:** `365044355934ca604cb9263a97a9a293302ede0d`

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts\run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust --json-out AI_Vault/experiments/R1-25_treatment_rust_20261601_40games.json --overwrite
```

Baseline (fixed, do not re-baseline): `R1-12_baseline_python_20261601_40games.json` → **3138.013 s**

## Artifacts

| Run | `total_wall_seconds` | JSON |
| --- | --- | --- |
| Treatment (R1-25) | **1422.921** | `R1-25_treatment_rust_20261601_40games.json` |
| Baseline (R1-12) | **3138.013** | `R1-12_baseline_python_20261601_40games.json` |

## SC-PERF-1 verdict

| Metric | Value |
| --- | --- |
| Ratio (rust / python) | **0.454** |
| Target | ≤ **0.50** |
| Result | **Pass** |

## Per-seed (panel)

| Seed | `wall_seconds` |
| --- | --- |
| 20261601 | 12.51 |
| 20261612 | **916.77** |
| 20261613 | 7.33 |
| … | see JSON `games_detail` |

## Parity spot-check

`tests/test_match_eval_rust_backend.py` — exit 0 (python vs rust spreads on fixed seeds).

## Interpretation (not a strength claim)

Wall time improved vs R1-19 (**2600.0 s**, ratio **0.829**) after Rust exact endgame on the champion path. Seed **20261612** remains the largest single-game cost (~917 s) but no longer dominates the panel total enough to fail SC-PERF-1.
