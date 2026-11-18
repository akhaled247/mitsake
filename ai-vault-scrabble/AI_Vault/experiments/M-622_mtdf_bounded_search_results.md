# M622 result: MTD(f) bounded exact endgame search

**Date:** 2026-11-14. **Primary family:** Search structure and endgame solving. **Disposition:** correctness passed; preregistered useful-throughput gate failed on the development cohort. No playing-strength claim.

## Frozen experiment

The implementation, source, Rust release extension, runner, cohort hashes, and fixed schedule were frozen before timed outcomes. The run used only M621 development states m621-dev-002, -005, -007, and -008. M621's held-out move and oracle outcomes were not loaded or searched. Each arm received two 6-second calls per state, with order rotated by repetition. The full preregistration and source transfer review are archived alongside this report.

Small Rust fixtures independently compared MTD(f) against exhaustive minimax for both root-turn polarities, checked the selected action's oracle value, and exercised a forced terminal pass. Both targeted Rust tests passed. All timed-call actions, including incomplete legal fallbacks, passed legality validation.

## Result

| State | Full-window alpha-beta completions | MTD(f) completions | Completed exact values | MTD(f) passes/call |
|---|---:|---:|---|---:|
| m621-dev-002 | 2/2 | 0/2 | Baseline +100 | 10, 10 |
| m621-dev-005 | 2/2 | 2/2 | Both +123 | 26, 26 |
| m621-dev-007 | 2/2 | 2/2 | Both +100 | 16, 16 |
| m621-dev-008 | 0/2 | 0/2 | None | 2, 2 |
| **Total** | **6/8** | **4/8** | Same wherever both completed | — |

The primary completion difference was **-2**, against the preregistered +2 advancement requirement. The gate failed. MTD(f) did not improve exact-reference feasibility on this cohort.

Work counts illustrate mixed position dependence. On m621-dev-005, MTD(f) completed both calls but visited 24,083 nodes versus the baseline's 10,344 and took about 2.78s versus 1.39s. On m621-dev-007, MTD(f) completed both calls with 8,850 nodes versus 9,162 and about 1.12s versus 1.45s. On m621-dev-002, baseline completed in about 4.61s and 31,886 nodes while MTD(f) reached the 6s deadline after about 52,000 nodes. These descriptive figures do not override the frozen completion endpoint.

## Interpretation and next step

The registered claim that this MTD(f) driver increases completions at six seconds is rejected for these four states. Correctness fixtures and matching completed values show no detected value or root-action defect. The varied pass counts and opposite throughput patterns indicate that repeated null-window root passes can either reuse enough work or impose substantial overhead depending on the position. The initial guess of zero was far from both observed positive values (+100 and +123); this is a plausible source of extra passes, but the experiment did not isolate its causal contribution. A single-bound TT may also limit reuse, but that was not measured independently.

Do not retune this implementation or reuse these four states for a new search variant. Do not change solver defaults, champion, official benchmark, or claim strength improvement. Any MTD(f) follow-up needs a substantive new mechanism, fresh development states, and its own preregistration. Preserve the opt-in root mode only as a research diagnostic pending a later disposition of the code.

## Reproduction

From `mitsake/`:

```powershell
$env:PYTHONHOME='C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0'
cargo test --manifest-path scrabble_native/Cargo.toml mtdf_matches_oracle_for_maximizing_and_forced_terminal_root --lib
cargo test --manifest-path scrabble_native/Cargo.toml exact_root_minimizes_when_requested_perspective_is_not_to_move --lib
.\.venv\Scripts\python.exe -m maturin develop --release --manifest-path scrabble_native/Cargo.toml
.\.venv\Scripts\python.exe scripts\m622_mtdf_bounded_search.py run
```

The run runner refuses to collect unless the source/runtime/data manifest matches `M-622_implementation_freeze.json`. Raw per-call rows and freeze hashes are in `M-622_mtdf_bounded_search_results.json` and `M-622_implementation_freeze.json`.
