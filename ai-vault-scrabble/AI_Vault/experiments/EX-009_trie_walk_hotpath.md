# EX-009: Trie walk hot path (edges + rack array)

Date: 2026-10-10, session 5.

## Hypothesis

`walk` spends significant time on `dict.items()` traversal and string-keyed rack counts. Frozen sorted `TrieNode.edges` and a length-27 int rack vector reduce per-step overhead without changing enumeration semantics.

## Predicted effect

Modest wall-time reduction on search benchmarks; identical legal move sets and max scores.

## Correctness

- Full `pytest` (45 tests).
- `test_max_score_generation.py` unchanged pass.
- Benchmark seed 0, 5×4: same search/greedy notation as EX-007.

## Baseline (session 5 verify, pre–EX-009)

`search_benchmark_suite_session5_verify_2026-10-10.json`

| Position | Search wall (s) | Reply gens/s |
| --- | ---: | ---: |
| opening | 1.390 | 14.39 |
| crowded | 3.768 | 5.31 |

## After EX-009

`search_benchmark_suite_session5_after_EX009_2026-10-10.json`

| Position | Search wall (s) | Reply gens/s | Search move |
| --- | ---: | ---: | --- |
| opening | 1.118 | 17.89 | H8 PIBAL 20 |
| crowded | 3.442 | 5.81 | 7G FACT 27 |

Crowded **−8.6%** vs session 5 verify; **−3.7%** vs EX-007 artifact (3.576 s); cumulative **−32%** vs session 4 pre–EX-007 (5.040 s).

## Implementation

- `lexicon._finalize_trie` → `TrieNode.edges`
- `moves._rack_counts` → `list[int]` length 27; `walk` uses bitmask + `edges`

## Result

**Supported** for performance; semantics preserved on benchmark. Not sufficient for 50 reply gens/s.

## Decision

**CHANGE DIRECTION** to EX-008 native prototype once toolchain available; further Python trie tweaks likely low yield (Branch G/K).
