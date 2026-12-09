# M951 calibrated best-play split diagnostic

## Decision

**Attribution remains provisional / NO-GO.** Removing nested rack mutation clocks substantially reduced the overestimate. Position-major sampling and parity checks passed, but the uncalibrated split still exceeded parent traversal on every call. Clock-pair calibration reduced the pooled estimate below the parent bucket, but it relies on calibration subtraction and clamps negative observations; the in-code `split_trustworthy` flag remained false. Do not treat these category shares as established attribution yet.

## Protocol

- Frozen M951 cohort: same 20 mid-bag public states, seeds `20298091`–`20298110`.
- Position-major order: one ordinary warmup per state, then 80 consecutive ordinary/profiled pairs for that state; **1,600** profiled calls.
- Per-position phase coverage: all 32 offsets at least twice on **20/20** positions.
- Ordinary/profiled best move and count parity: **1,600/1,600**. Ordinary move/count also matched the warmup on **1,600/1,600**.
- Aggregate legal action count: **1,678,800**.
- Isolated release `maxscore-profile` extension; venv binary unchanged. No source/docs changes by Cursor.

## Measurements

Parent `remaining_traversal_ns`: **5,103,907,300 ns**.

| Category | Total ops | Sampled ops | Sampled ns | Timer pairs |
| --- | ---: | ---: | ---: | ---: |
| Occupied lookup | 11,226,400 | 350,841 | 21,998,200 | 350,841 |
| Empty-cell processing, including rack mutations | 53,364,000 | 1,667,624 | 214,448,900 | 3,603,965 timer segments |
| Terminal callback/prologue | 65,017,200 | 2,031,789 | 126,727,700 | 2,031,789 |

Sampled rack mutation groups: **3,941,099** (mean 2.363 per sampled empty cell); counted without separate timers. Back-to-back Instant-pair calibration: per-call median **47 ns**, mean **48.044 ns** (n=1,600).

| Pooled exclusive estimate | Total | Ratio to parent |
| --- | ---: | ---: |
| Uncalibrated | 11,621,562,618 ns | 2.277× |
| Clock-pair calibrated, negative per-category observations clamped to zero | 2,539,215,477 ns | 0.498× |

Calibrated estimates did not exceed parent on **20/20** positions, but produced negative observations for occupied **120** calls, empty **36**, and terminal **47**. `split_trustworthy` remained false on **1,600/1,600** because it evaluates uncalibrated per-call buckets. Calibration is diagnostic only and may overcorrect; the remaining half of parent traversal is unclassified.

## Tests and scope

- `cargo test --features maxscore-profile`: **148 passed, 0 failed, 4 ignored**.
- Default `cargo test`: **142 passed, 0 failed, 4 ignored**.
- No game, Macondo, benchmark, official seed, Moves/Sec or Win Rate measurement, or engine optimization.
- Raw JSON: `2026-12-07-m951-bestplay-walk-split-calibrated.json`.
- Next: quantify per-position and per-call uncertainty for calibrated estimates; retain NO-GO until a measurement passes a preregistered integrity and repeatability gate without relying on unexplained clamping.
