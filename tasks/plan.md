# Implementation plan: R1-P Phase 2 — SC-PERF-1 close

## Overview

Finish the Rust performance initiative by removing the **panel outlier** cost (seed **`20261612` ≈ 80%** of R1-19 wall) via **Rust exact endgame**, then re-run SC-PERF-1. Champion kwargs and baseline JSON are **fixed**; do not weaken the gate.

**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`todo.md`](todo.md)  
**Historical roadmap (archived in git):** `docs/plan/six-month-strength-roadmap.md`

## Success criteria (unchanged)

| ID | Pass |
| --- | --- |
| **SC-PERF-1** | 40-game `base_seed=20261601`, champion 6×4, exact on — rust wall ≤ **50%** of **3138.013 s** (`R1-12_baseline_python_20261601_40games.json`) |
| **SC-PERF-2** | Full pytest with rust path; promotion only after R1-20 |
| **SC-PERF-3** | Dual-run parity before default flip; `SCRABBLE_ENGINE=python` escape hatch until `DECISION_LOG` |

## Evidence (why Phase 2 → closed)

| Item | Finding |
| --- | --- |
| R1-19 treatment | **2600.0 s** total; ratio **0.829** vs baseline |
| R1-21 attribution | Exact **~8%** of search wall on `20261612` at slice rev; R1-19 outlier row not reproduced at HEAD |
| R1-25 treatment | **1422.921 s**; ratio **0.454** vs **3138.013 s** baseline — **SC-PERF-1 pass** |
| R1-22–23 | `endgame.rs` + champion `native_solve_exact` |
| R1-20 | Default `SCRABBLE_ENGINE=rust` (D-R1-3) |

## Architecture

- **Measure first (R1-21):** per-game / per-ply `SearchStats` on panel seeds.
- **Port (R1-22):** `scrabble_native/src/endgame.rs`; oracle parity tests.
- **Wire (R1-23):** one PyO3 call from `SearchAgent` when exact-eligible on rust path.
- **Prove (R1-25):** same panel command as R1-19; new artifact prefix `R1-25_*`.
- **Promote (R1-20):** only if R1-25 ratio ≤ **0.50** + vault gates.

## Dependency graph

```text
R1-21 PERF-1 panel attribution
    └── R1-22 Rust solve_exact core
            └── R1-23 Wire rust exact in SearchAgent
                    ├── R1-24 Optional stats trim
                    └── R1-25 SC-PERF-1 re-run
                            └── R1-20 D-R1-1 (if pass)
R1-18b docs (parallel anytime)
```

## Standard gates (every iteration)

```text
cd ai-vault-scrabble\scrabble_native && cargo test
cd ai-vault-scrabble && .venv\Scripts\python.exe -m maturin develop
cd ai-vault-scrabble && .venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Forbidden

- Lower SC-PERF-1 threshold or turn off `search_exact_endgame` to pass the gate.
- Change champion search kwargs / rollout defaults for strength.
- Default `SCRABBLE_ENGINE=rust` before R1-20 + `DECISION_LOG`.
- Claim adoption from wall time without R1-25 artifact.

## Exit

**DONE:** All boxes in [`todo.md`](todo.md) checked; SC-PERF-1 pass; pytest + cargo green; checkpoint + loop exit report.

**HALTED:** `LOOP|status=HALTED|reason=sc_perf_1_blocked` with R1-25 (or last) artifact; constraints unchanged.

## Open questions (owner)

1. Approve R1-22–23 exact port if R1-21 confirms hypothesis (expected yes).
2. If R1-25 still misses: fund exact search optimizations (TT ordering) as new slice — not gate weaken.
