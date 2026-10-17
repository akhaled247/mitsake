# R1-12 — SC-PERF-1 wall-time panel (no strength claim)

**Date:** 2026-10-17  
**Initiative:** R1 rust search backend vs Python search backend at champion kwargs (6×4, `max_score` reply, `legacy` rollout, depth 1, exact endgame on, guard on).

## Commands (verbatim)

From `ai-vault-scrabble/`:

```text
.venv\Scripts\python.exe scripts/run_strength_panel.py --base-seed 20261601 --games 40 --search-engine python --json-out AI_Vault/experiments/R1-12_baseline_python_20261601_40games.json --overwrite
```

```text
.venv\Scripts\python.exe scripts/run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust --json-out AI_Vault/experiments/R1-12_treatment_rust_20261601_40games.json --overwrite
```

## Artifacts

| Run | `search_backend` | `movegen_backend` | `total_wall_seconds` | JSON |
| --- | --- | --- | --- | --- |
| Baseline | `python` | `python` | **3138.013** | `R1-12_baseline_python_20261601_40games.json` |
| Treatment | `rust` | `python` | **3210.768** | `R1-12_treatment_rust_20261601_40games.json` |

Both: `git_revision` **4ee5c1e54821204ae6d306fb7bbf45caa061940d**, seeds `20261601`–`20261640`, champion kwargs as in JSON headers.

## SC-PERF-1 verdict

| Metric | Value |
| --- | --- |
| Ratio (rust / python) | **1.023** |
| Target | ≤ **0.50** (`docs/spec/rust-engine-rewrite.md` SC-PERF-1) |
| Result | **Miss** — rust path is ~2.3% slower, not faster |

## Interpretation (not a strength claim)

- Rust currently accelerates movegen/list_plays; depth-1 rollout trials and exact endgame remain on the Python path when eligible.
- Until rollout/endgame move to Rust (or reply uses `SCRABBLE_NATIVE=1` consistently), SC-PERF-1 should not be expected to pass.
- **Do not** promote `SCRABBLE_ENGINE=rust` as default (`D-R1-1`) on wall time alone.

## Reference

- R1-0 two-game python baseline (`37.972` s) is **not** comparable to this 40-game exact-endgame panel; use the 40-game python row above for SC-PERF-1 at this `HEAD`.
