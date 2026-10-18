# R1-21 — Panel PERF-1 attribution (rust champion path)

**Date:** 2026-10-17  
**git_revision:** `365044355934ca604cb9263a97a9a293302ede0d` (see JSON; may differ from R1-19 artifact rev)

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts\r1_21_panel_attribution.py --overwrite
```

## Artifacts

| File | Role |
| --- | --- |
| `R1-21_panel_attribution_rust.json` | Per-game / per-ply `SearchStats` aggregates |
| `R1-21_panel_attribution_run.log` | stderr progress |

## Per-game summary (search agent only)

| Seed | R1-19 game `wall_seconds` | This run `match_wall_seconds` | `search_wall_seconds` | `exact_seconds` | `exact_ply_count` | `exact_fraction_of_search_wall` |
| --- | --- | --- | --- | --- | --- | --- |
| 20261601 | 11.74 | 12.34 | 11.16 | 0.03 | 1 | 0.003 |
| **20261612** | **2086.59** | **12.28** | **12.04** | **0.96** | 1 | **0.080** |
| 20261603 | 22.53 | 20.89 | 18.73 | 2.64 | 1 | 0.141 |
| 20261607 | 26.17 | 28.14 | 25.73 | 0.19 | 1 | 0.007 |
| 20261621 | 22.34 | 24.12 | 21.58 | 3.18 | 1 | 0.147 |
| 20261632 | (top-5) | 19.62 | 17.49 | 3.54 | 2 | 0.203 |

## Does exact dominate `20261612`?

**No (on this tree).** On seed `20261612`, exact search time is **~0.96 s** of **~12.0 s** search-agent wall (**~8%**), with a single exact-eligible ply. Rollout + root generation dominate search plies.

**R1-19 outlier note:** The same seed in `R1-19_treatment_rust_20261601_40games.json` logged **~2087 s** game wall. A one-game `play_series_recorded` replay at current `HEAD` for that seed completes in **~18 s** (`SCRABBLE_ENGINE=rust`). Treat the R1-19 row as historical artifact; do not attribute the current gap to Python `solve_exact` without re-validating that run.

## Interpretation (not strength)

- Attribution measures **search-side** plies only (panel matchup: search vs heuristic).
- Exact endgame is a small fraction of search wall on attributed seeds today; Rust exact port (R1-22+) still removes Python solver + extra root gen on exact-eligible plies.

## Verification

```text
.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

`python -m pytest --tb=line --override-ini addopts= -q` — **281 passed**, 1 skipped (session 51).
