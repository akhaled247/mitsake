---
title: Seedless max-score record/covers/score exact call counts
audience: agent
agent_load: default
date: 2026-12-06
---

# Count-only diagnostic (no Instant, no algorithm change)

Cargo feature `maxscore-profile` only. `PROFILE_DIAG_COUNTS_ENABLED` is armed solely inside `generate_plays_max_score_profiled` (same guard lifecycle as walk-split). Ordinary `scan_line_inner::<false, false>` and best-play `::<true, false>` do not increment. No seeds, harness, Macondo, TASK, prereg, or commit.

## Method

Integer TLS counters reset per profiled call:

- `record_calls` — every `record` callback entry
- `covers_eval_calls` — `covers()` (skipped when `placed` is empty)
- `placement_score_eval_calls` — `placement_scored_play` / `placement_score_total`

No Instant on these counters. Existing nested/walk-split timers unchanged.

## Validation

- `cargo test --features maxscore-profile maxscore_profile`: **3 passed** (144 filtered).
- `maturin develop --release --features maxscore-profile`.
- `pytest tests/test_maxscore_profile.py`: **1 skipped, 2 passed**.
- Seedless script (all three fixtures), cache off, exit 0.

## After-one-greedy exact counts (parity 29/406, visits 8924)

Prior bounds: plays **406**, terminal prologue **8914**. Exact now:

| counter | value |
| --- | ---: |
| occupied-child ops | 1257 |
| empty-cell ops | 7667 |
| terminal prologue | 8914 |
| **record_calls** | **2219** |
| **covers_eval_calls** | **2218** |
| **placement_score_eval_calls** | **406** |

`placement_score_eval_calls` equals legal count. Follow-up origin counting established that all **406** covers-passing records are unique on this fixture: **1,812** nonempty callback records fail `covers()`, and one empty `record` entry short-circuits before the `covers()` call (2219−2218). The 406 score evaluations therefore equal the accepted legal count here. See `2026-12-06-maxscore-covers-origin.md` for the exact origin histogram and categories.

## Other fixtures (parity exact)

- sample_opening: **24/924**, visits **6480**; record **2080**, covers **2080**, score **924**.
- empty_board_AEINRST: **66/2392**, visits **12560**; record **4496**, covers **4496**, score **2392**.

Counts matched first-call and timed-mean (deterministic).

## Installed runtime after session

`maturin develop --release` without the feature. `max_play_score_profiled` **absent**; `best_play_profiled` **present**. Full suites not rerun.

Limitations: feature-build ordinary/best-play still see a false TLS guard load at the bump sites; default build strips them. Counts do not time callback cost. Walk-split scaled ns remain untrustworthy (prior overshoot). Next unused official seed remains **20299015**.
