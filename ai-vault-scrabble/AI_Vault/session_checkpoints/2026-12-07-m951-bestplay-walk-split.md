# M951 best-play traversal split diagnostic

## Decision

**Measurement failed; no candidate.** The opt-in profiler preserved best-play and play-count parity, but the split integrity check rejected every sample. Do not interpret the category timings as exclusive traversal shares.

## Protocol and provenance

- Frozen cohort: 20 public mid-bag turns from M951 independent-sampling traces `20298091`–`20298110`, using the same state loader as the 2026-12-07 PerfView smoke helper.
- Warmup: one ordinary `best_play` pass. Recorded: 80 passes × 20 states = **1,600** profiled calls.
- Aggregate returned-action count: **1,678,800**.
- Isolated release wheel built with `maxscore-profile`, separate Cargo target and temporary site. Normal venv `.pyd` SHA-256 was unchanged. No product source or docs were edited by Cursor.
- Extension loaded from `%TEMP%\m951_bestplay_split_6342901c\isolated_site\scrabble_native\__init__.py`.
- Raw agent summary: `2026-12-07-m951-bestplay-walk-split.json` (copied from `%TEMP%\m951_bestplay_split_6342901c\summary.json`).

## Integrity results

- Ordinary/profiled best move parity: **1,600/1,600**; play-count parity: **1,600/1,600**; each of 20 positions: **80/80** for both.
- Sample period: **32**; aggregate visits: **65,060,480**.
- `split_trustworthy`: **0/1,600**. Overshoot: **1,600/1,600**.
- Scaled category sum: **25,562,190,160 ns**; parent `remaining_traversal_ns`: **5,829,935,500 ns**; overshoot sum: **19,732,254,660 ns**.
- The empty-cell scaled estimate alone was **20,681,601,465 ns**. Deterministic every-32 samples therefore do not support trustworthy extrapolation on this workload. This is an estimator/instrumentation failure, not evidence that the engine exceeded its runtime or a performance regression.

## Test status and scope

- `cargo test --features maxscore-profile`: **146 passed, 0 failed, 4 ignored**.
- Default `cargo test`: **142 passed, 0 failed, 4 ignored**.
- No game benchmark, official seed, strength claim, or engine optimization was run. No metric for Moves/Sec or Win Rate was produced.
- Next: repair or replace the sample estimator, preregister the revised diagnostic, then rerun this same frozen cohort with parity and integrity checks.
