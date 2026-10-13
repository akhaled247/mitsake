# EX-007: Incremental max opponent reply score (no full reply list)

Date: 2026-10-10, session 4.

## Hypothesis

`SearchAgent` uses only `max(reply.score)` per simulated opponent rack. Materializing and sorting full reply lists during simulations wastes CPU and memory without changing search semantics.

## Predicted effect

Lower wall time and higher reply gens/s on crowded positions; **unchanged** chosen move for fixed seed/config.

## Correctness checks

- `tests/test_max_score_generation.py`: `generate_plays_max_score` count and max match `generate_plays` on opening and `after_one_greedy_opening`.
- Full `pytest` (45 tests).
- `search_benchmark` seed 0, 5×4: same greedy/search notation as session 4 baseline.

## Configuration

| Field | Value |
| --- | --- |
| Opening JSON | `AI_Vault/experiments/sample_opening.json` |
| Seed | 0 |
| Candidates × trials | 5 × 4 |

## Baseline (session 4, pre-change)

`search_benchmark_suite_session4_baseline_2026-10-10.json`

| Position | Search wall (s) | Reply gens/s | Search move |
| --- | ---: | ---: | --- |
| opening_seed7 | 1.528 | 13.09 | H8 PIBAL 20 |
| after_one_greedy_opening | 5.040 | 3.97 | 7G FACT 27 |

## After EX-007

`search_benchmark_suite_session4_after_EX007_2026-10-10.json`

| Position | Search wall (s) | Reply gens/s | Search move |
| --- | ---: | ---: | --- |
| opening_seed7 | 1.320 | 15.15 | H8 PIBAL 20 |
| after_one_greedy_opening | 3.576 | 5.59 | 7G FACT 27 |

Crowded wall **−29%**; opening **−14%**. Counters unchanged (20 reply gens, max 19,036 replies/gen).

## Implementation

- `generate_plays_max_score` + `PlaySearchSummary` in `moves.py`.
- `placement_score_total` / `score_only` path in `rules.py` for reply scoring.
- `SearchAgent` opponent loop calls `generate_plays_max_score` instead of `generate_plays`.

## Result

**Supported:** semantics preserved (same moves); measurable speedup on both benchmark positions. Does **not** meet 50 reply gens/s.

## Limitations

Root move list and equity ranking still call full `generate_plays`. Trie enumeration cost dominates; no algorithmic reduction in legal move count.
