---
title: Seedless max-score covers-false reach classification
audience: agent
agent_load: default
date: 2026-12-06
---

# Count-only diagnostic; no algorithm change

Feature `maxscore-profile` classified nonempty `record` callbacks that fail `covers()` on the same after-one-greedy `generate_plays_max_score` fixture. Capture uses lane/fixed/start plus remaining rack tile sum (original rack minus placed length, blanks included). No Instant on these counters. Default feature-off build unchanged. No seed, benchmark, match, TASK, RESEARCH_LOG, or AGENT_CURRENT edit.

## After-one-greedy identity

Parity: max score **29**, legal count **406**.

| counter | value |
| --- | ---: |
| record_calls | 2219 |
| covers_eval_calls | 2218 |
| covers_passing_records | 406 |
| covers_false_records | 1812 |
| empty-record short circuit (`record_calls - covers_eval_calls`) | 1 |

`covers_eval_calls = covers_passing_records + covers_false_records` (2218 = 406 + 1812).

## Covers-false split (exclusive)

| class | value |
| --- | ---: |
| no future rightward anchor | 0 |
| remaining insufficient | 126 |
| next rightward anchor reachable with remaining rack | 1686 |
| sum | 1812 |

Reachable means remaining rack tiles ≥ empty board squares in `(rightmost placed, next anchor]` (occupied cells free). Empty-span histogram counts empties in `[rightmost placed, next anchor]` inclusive.

## Field histograms (counts)

- placed_len: `{2: 378, 3: 832, 4: 506, 5: 96}`
- leftmost: `{0: 520, 1: 459, 2: 411, 3: 289, 4: 115, 5: 18}`
- rightmost: `{1: 90, 2: 315, 3: 399, 4: 441, 5: 441, 6: 126}`
- next_anchor: `{2: 9, 3: 88, 6: 1135, 7: 580}` (none: 0)
- empty_span: `{2: 520, 3: 459, 4: 411, 5: 289, 6: 115, 7: 18}`
- remaining_rack: `{2: 96, 3: 506, 4: 832, 5: 378}`
- reachable: `{0: 126, 1: 1686}`
- walk_start: `{0: 520, 1: 459, 2: 411, 3: 289, 4: 115, 5: 18}`
- fixed: `{2: 290, 3: 227, 4: 227, 5: 227, 6: 271, 7: 236, 8: 334}`
- horizontal: `{0: 1715, 1: 97}` (0 = vertical)

Composite keys: **36**, sum **1812**. All 126 insufficient rows have `leftmost=0`, `next_anchor=7`, and `ok0`.

This is one fixture. It does not prove a pruning rule is completeness-safe. Most rejected paths still have enough remaining tiles to reach the next rightward empty-anchor; tile count to that anchor is not the dominant reject reason here.

## Validation

- `cargo test --features maxscore-profile maxscore_profile`: 3 passed, 144 filtered.
- `cargo check` default (feature off) passed.
- `pytest tests/test_maxscore_profile.py` with feature: 2 passed, 1 skipped.
- Seedless script `--only after_one_greedy`: exit 0, `parity_exact` true.
- Restored `maturin develop --release` without the feature: `max_play_score_profiled` absent; `best_play_profiled` present.

No full suite, official seed, or algorithm change.
