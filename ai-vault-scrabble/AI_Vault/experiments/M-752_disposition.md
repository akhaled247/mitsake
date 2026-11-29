# M752 parallel worker-count integration disposition

**Date:** 2026-11-20. **Status:** feasibility gate passed. **Scope:** fixed-work local benchmark only; no strength inference.

## Integration

The opt-in Rust parallel-rollout path previously fixed its worker pool at four. `MITSAKE_SEARCH_PARALLEL_WORKERS` now requests a worker count, bounded by Rust `available_parallelism()` and the number of scheduled jobs. The default remains four; the standard SearchAgent path and champion defaults are unchanged. Worker telemetry now retains the configured pool width instead of truncating cumulative counts at four.

Source-level transfer: Macondo Simmer initializes its worker count from `runtime.NumCPU()` and has a `SetThreads` override. MAGPIE's intra-game mode assigns configured threads to one active move. M752 adapts this established thread-allocation behavior to Mitsake's existing native parallel rollout implementation; no external source was copied.

## Verification

- `cargo check --lib`: PASS.
- `maturin develop`: PASS; native extension rebuilt and installed in the local virtual environment.
- Focused pytest: **5 passed**, covering default four-worker behavior, explicit 16-worker requests, fixed 12-root scheduler and top-two scheduler.
- `cargo test --lib`: compilation succeeded, but the test executable failed during PyO3 embedded-Python startup (`ModuleNotFoundError: encodings`).
- `cargo fmt --check`: reports existing unrelated formatting differences across `lib.rs` and `search.rs`; the workspace was not globally reformatted.
- M752 collector: four local positions; both actions legal in all eight runs; same selected action on all four paired roots; full-trial counts matched between arms; no time-cap hit. Macondo official seeds untouched.

## Measured fixed-work result

| Root | 4 workers (s) | 16 workers (s) | Speedup | Full trials, both arms | Same legal action |
|---:|---:|---:|---:|---:|:---:|
| 1 | 3.963 | 1.309 | 3.03× | 144 | Yes |
| 2 | 2.006 | 1.370 | 1.46× | 136 | Yes |
| 3 | 6.361 | 3.136 | 2.03× | 152 | Yes |
| 4 | 5.104 | 2.533 | 2.01× | 176 | Yes |
| **Median** | — | — | **2.02×** | — | **4/4** |

The preregistered practical screen passed its median ≥1.5× speed and ≥3/4 action-agreement thresholds. Process CPU was 5.28–17.78 s at four workers and 4.92–20.53 s at 16 workers. This small local sample supports a throughput claim for this fixed workload only. It does not demonstrate competitive strength or per-game CPU efficiency.

Protocol clarification: `candidates=12` with `candidate_pool="equity_score_union"` produces a deduplicated union wider than 12 on these roots. Effective evaluated root counts were 17–22, inferred from the eight trials per root and reported completed trial totals. Each root's two arms had the same actual work. `depth2_candidate_root_ids` was empty in native telemetry; top-action parity and full/fallback job accounting were available. Fix this diagnostics field before the subsequent per-game telemetry analysis.

## Artifacts and disposition

- Results: `M-752_parallel_worker_results.json`, SHA-256 `E3E08D4CCC846016E5F3F48E195F643FD2DBAA5BF7564CEE34BAB1157EB202AE`.
- Preregistration: `M-752_cpu_matched_parallel_worker_preregistration.md`.
- Exact code freeze: `M-752_implementation_freeze.json`.
- Local one-shot seeds 7520001–7520004 are retired. No official Macondo target seed was consumed or reserved; next fresh official seed remains 20297180.
- The implementation remains an opt-in research control. No champion/default promotion has been made.

## Next step

Run a fresh, seat-swapped exploratory screen of this 16-worker fixed-work profile against pinned Macondo v0.13.9 SIMMING. Use per-cluster failure containment, preserve per-game results as they complete, record total game wall time and process CPU, and interpret the small game count as descriptive only. Keep current defaults unchanged.
