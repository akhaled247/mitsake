# R1-19 — SC-PERF-1 re-run (R1-P hot path)

**Date:** 2026-10-17  
**git_revision:** `896c7711f0f990cf64e637022044fabd88dff810`

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts\run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust --json-out AI_Vault/experiments/R1-19_treatment_rust_20261601_40games.json --overwrite
```

Baseline (fixed python reference, do not re-run for gate):

- `R1-12_baseline_python_20261601_40games.json` → `total_wall_seconds` **3138.013**

## Artifacts

| Run | `search_backend` | `movegen_backend` | `total_wall_seconds` | JSON |
| --- | --- | --- | --- | --- |
| Treatment (R1-P) | `rust` | `native` | **2600.047** | `R1-19_treatment_rust_20261601_40games.json` |
| Baseline (R1-12) | `python` | `python` | **3138.013** | `R1-12_baseline_python_20261601_40games.json` |

## SC-PERF-1 verdict

| Metric | Value |
| --- | --- |
| Ratio (rust / python) | **0.829** |
| Target | ≤ **0.50** |
| Result | **Miss** — ~17% wall reduction vs baseline; target not met |

## Parity spot-check

- `tests/test_match_eval_rust_backend.py` — 2-game spreads match python vs rust (`seed=20261650`, exact off) — green in session gate.

## Interpretation (not a strength claim)

- Wired `search_choose` removed Python reply max-score from the champion rust path; 40-game wall improved vs R1-12 treatment (**3210.8 s**, ratio **1.023**).
- Remaining gap to **0.50** likely includes Python `solve_exact` on exact-eligible plies (Option B), PyO3/board packing per ply, and non-search Python in `match_eval`.

## Next hypothesis (not executed this session)

- Port or bound exact endgame (R1-9 Path A) or measure exact fraction on panel seeds before further micro-opts.
