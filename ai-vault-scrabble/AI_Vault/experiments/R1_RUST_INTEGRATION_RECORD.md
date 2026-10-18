# R1 — Rust engine integration record

**Initiative:** R1 rust search / movegen / exact endgame vs Python champion path.  
**Not a strength claim** unless a separate preregistered match says so. Wall metrics are SC-PERF-1 only.

**Canonical panel JSON (keep in repo):**

| Role | `total_wall_seconds` | File |
| --- | --- | --- |
| SC-PERF-1 python baseline (fixed; do not re-baseline) | **3138.013** | `R1-12_baseline_python_20261601_40games.json` |
| SC-PERF-1 rust treatment (Phase 2, adopted) | **1422.921** | `R1-25_treatment_rust_20261601_40games.json` |

**Adoption:** `D-R1-3` — default `SCRABBLE_ENGINE=rust`, opt-out `python`; Rust exact endgame on champion path (`native_solve_exact`). Spec gate: `docs/spec/rust-engine-rewrite.md` SC-PERF-1 (ratio ≤ **0.50**).

---

## Code delivered (interface summary)

| Slice | What shipped |
| --- | --- |
| R1-0b | Browser UI removed (`web_server`, `web/`). |
| R1-0 | 2-game movegen smoke (python vs `SCRABBLE_NATIVE=1`); not comparable to 40-game SC-PERF-1. |
| R1-12 | First 40-game SC-PERF-1 pair; rust rollout still Python-heavy → **miss**. |
| R1-14–R1-15 | PERF-0 attribution: reply max-score dominated python wall (~99% crowded fixture); wired `search_choose` → reply in Rust. |
| R1-19 | 40-game panel after hot path → **miss** (0.829). |
| R1-21 | Panel attribution script (`scripts/r1_21_panel_attribution.py`): exact ≪ rollout on attributed seeds. |
| R1-22–R1-23 | `scrabble_native/src/endgame.rs`, `solve_exact_endgame`, `tests/test_rust_endgame_parity.py`, `SearchAgent` → `native_solve_exact`. |
| R1-20 | `tests/conftest.py` forces `SCRABBLE_ENGINE=python` except `test_rust_*`. |
| R1-25 | SC-PERF-1 **pass** (0.454). |

**Rebuild:** from `ai-vault-scrabble/`, `.venv\Scripts\python.exe -m maturin develop` in `scrabble_native/`.

---

## SC-PERF-1 timeline (40 games, seeds `20261601`–`20261640`, champion 6×4, exact on, guard on)

Baseline row is always `R1-12_baseline_python_20261601_40games.json` (**3138.013 s**).

| Id | Treatment wall (s) | Ratio (rust/python) | Gate | Notes |
| --- | --- | --- | --- | --- |
| R1-12 | 3210.768 (rust search, python movegen) | **1.023** | Miss | Rust slower than python at first integration. |
| R1-19 | 2600.047 (rust + native movegen, `search_choose`) | **0.829** | Miss | ~17% vs baseline; Python `solve_exact` still on path. |
| R1-25 | **1422.921** (rust + native + rust exact) | **0.454** | **Pass** | vs R1-19: −1177 s panel (~45% of prior rust wall). |

**2-game movegen-only (R1-0, not SC-PERF-1):** python **37.972 s** vs native movegen **19.845 s** (`git` 4ee5c1e).

---

## Attribution (why the hot path mattered)

### R1-14 PERF-0 (three fixtures, python backend)

| Fixture | `wall_seconds` | `reply_fraction` |
| --- | --- | --- |
| opening_seed7 | 2.476 | **0.977** |
| after_one_greedy_opening | 5.981 | **0.992** |
| empty_bag_8_rack_tiles | 0.027 | **0.890** |

Post–`search_choose` rust crowded fixture: `reply_fraction` **0.0**, `opponent_reply_max_score_calls` **0**.

### R1-21 panel seeds (search agent wall only, rust champion)

Mandatory seeds `20261601`, `20261612` plus top wall seeds from the 40-game panel JSON.

| Seed | Prior R1-19 game wall (s) | Attributed `search_wall` (s) | `exact_seconds` | `exact_fraction_of_search_wall` |
| --- | --- | --- | --- | --- |
| 20261601 | 11.74 | 11.16 | 0.03 | 0.003 |
| **20261612** | **2086.59** (historical R1-19 artifact) | **12.04** | 0.96 | **0.080** |
| 20261603 | 22.53 | 18.73 | 2.64 | 0.141 |
| 20261607 | 26.17 | 25.73 | 0.19 | 0.007 |
| 20261621 | 22.34 | 21.58 | 3.18 | 0.147 |
| 20261632 | (top-5) | 17.49 | 3.54 | 0.203 |

**20261612:** R1-19 logged ~2087 s/game; replay at later `HEAD` ~18 s/game. Exact does **not** dominate search wall on current tree (~8% on `20261612`). R1-25 still lists ~917 s for that seed in `games_detail` — monitor outlier.

---

## Commands to reproduce (from `ai-vault-scrabble/`)

**Baseline (once per baseline revision):**

```text
.venv\Scripts\python.exe scripts/run_strength_panel.py --base-seed 20261601 --games 40 --search-engine python --json-out AI_Vault/experiments/R1-12_baseline_python_20261601_40games.json --overwrite
```

**Treatment (Phase 2):**

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts/run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust --json-out AI_Vault/experiments/R1-25_treatment_rust_20261601_40games.json --overwrite
```

**Panel attribution (writes scratch JSON by default):**

```text
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts/r1_21_panel_attribution.py --overwrite
```

**PERF-0 attribution (one JSON per backend):**

```text
.venv\Scripts\python.exe scripts/r1_14_perf0_attribution.py --json-out AI_Vault/experiments/perf0_attribution_scratch.json --overwrite
set SCRABBLE_ENGINE=rust
.venv\Scripts\python.exe scripts/r1_14_perf0_attribution.py --json-out AI_Vault/experiments/perf0_attribution_scratch_rust.json --overwrite
```

---

## Verification gates (session 51)

- `cargo test` — 5 passed  
- `maturin develop` — ok  
- `pytest` — 281 passed, 1 skipped  
- `tests/test_match_eval_rust_backend.py` — spread parity python vs rust  
- `tests/test_rust_endgame_parity.py` — exact endgame parity  

---

## Archived artifacts (removed after condense)

Per-slice `R1-*_results.md`, intermediate treatment JSON (R1-12 rust, R1-19), attribution JSON/logs, and R1-0 2-game JSON. Metrics above are the retained record; raw panel rows remain in the two canonical JSON files.
