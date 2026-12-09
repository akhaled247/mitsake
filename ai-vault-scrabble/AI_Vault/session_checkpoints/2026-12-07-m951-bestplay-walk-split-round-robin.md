# M951 best-play round-robin phase sampling diagnostic

## Decision

**Attribution failed; no candidate.** Round-robin sampling covered every phase and preserved outputs, but pooled sampled timings still exceeded the parent traversal bucket by 4.61×. Do not interpret the component shares.

## Protocol and provenance

- Frozen cohort: 20 M951 `independent_sampling` mid-bag states, seeds `20298091`–`20298110`, loaded with the same selection protocol as `2026-12-07-m951-perfview-etw-smoke.py`.
- One ordinary warmup pass, followed by 80 pass-major calls for each state: **1,600** profiled calls; action-count sum **1,678,800**.
- Isolated release wheel with `maxscore-profile`, separate Cargo target and temporary site. Venv extension SHA-256 was unchanged.
- Extension `__file__`: `%TEMP%\m951_bestplay_rr_phase_20261207-131316\isolated_site\scrabble_native\__init__.py`.
- Raw summary copied to `2026-12-07-m951-bestplay-walk-split-round-robin.json`.

## Parity and sampling

- Ordinary/profiled best move: **1,600/1,600**; play count: **1,600/1,600**; each position: **80/80** for both.
- Period **32**; call phase matched call index mod 32 on **1,600/1,600**. Cohort phases **0–31** each occurred **50** times. Pass-major order gave each individual position 8 distinct phases.
- No calls had zero samples; placed-stack scaled time did not exceed empty-cell scaled time.

## Raw cohort samples

| Category | Total ops | Sampled ops | Sampled ns | ns / sampled op |
| --- | ---: | ---: | ---: | ---: |
| Occupied lookup | 11,226,400 | 350,810 | 21,675,800 | 61.79 |
| Empty-cell process | 53,364,000 | 1,667,620 | 641,751,900 | 384.83 |
| Placed stack (nested in empty-cell) | 53,364,000 | 1,667,620 | 205,975,500 | 123.51 |
| Terminal callback/prologue | 65,017,200 | 2,031,780 | 126,254,900 | 62.14 |

Exclusive category estimate uses `(sum sampled ns / sum sampled ops) × sum total ops`; placed-stack is nested and excluded from the exclusive sum. Parent `remaining_traversal_ns` sum was **5,480,749,900 ns**.

| Estimate | Exclusive total | Overshoot vs parent |
| --- | ---: | ---: |
| Pooled cohort | 25,269,949,345 ns | 19,789,199,445 ns |
| Sum of per-position pooled estimates | 25,269,944,064 ns | 19,789,194,164 ns |
| Sum of per-call scaled estimates | 25,269,913,526 ns | 19,789,163,626 ns |

Empty-cell pooled estimate alone was **20,536,122,373 ns**. `split_trustworthy` passed **1/1,600** calls; overshoot occurred on **1,599/1,600**. Phase rotation fixed sampling phase coverage but not the discrepancy. Per-sample clock/pause overhead amplified by extrapolation is a plausible cause, not yet proven.

## Test status and scope

- `cargo test --features maxscore-profile`: **147 passed, 0 failed, 4 ignored**.
- Default `cargo test`: **142 passed, 0 failed, 4 ignored**.
- No game, Macondo, benchmark, official seed, Moves/Sec or Win Rate measurement, or engine optimization was run.
- Next: replace or calibrate the timer/pause measurement method, preregister it, then repeat this exact cohort with parity and aggregate integrity checks.
