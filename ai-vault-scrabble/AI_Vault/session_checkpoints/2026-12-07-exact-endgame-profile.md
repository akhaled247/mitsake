---
title: M-951 diagnostic exact-endgame workload audit
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame profile

## Scope

Diagnostic-only audit of local M951 `independent_sampling` control traces. Only predecision public position fields were parsed. Search-seat rows are `player == search_seat` and `agent_id == search`. Exact-endgame eligibility is `bag_count_before == 0` and public own rack size + mapped `opponent_rack_size_before` <= **6** (current `EXACT_ENDGAME_TILE_THRESHOLD`). The named field `opponent_rack_size_before` is absent at row top-level; it is taken as `rack_sizes_before[1-player]` and cross-checked against `public_view_before.opponent_rack_size`. PublicView reconstruction used `scripts.m312_posterior_phase_audit._view`. SearchAgent RNG seed is the fixed diagnostic value **0**, not archived game seeds. No engine/native/test/frozen M951/M959 edits. No games, benchmarks, pytest, or official seed reservation. Outputs omit rack letters, moves, scores, and boards.

Raw JSONL: `2026-12-07-exact-endgame-profile.jsonl`. Aggregate JSON: `2026-12-07-exact-endgame-profile.json`.

## Census

- Traces: **20**.
- Search-seat decisions scanned: **236**.
- Eligible total: **8**.
- Bag-empty but over threshold: **21**.

| trace | search_seat | eligible | bag_empty_over_threshold |
| --- | ---: | ---: | ---: |
| `20298091` | 13 | 0 | 2 |
| `20298092` | 12 | 1 | 2 |
| `20298093` | 12 | 1 | 0 |
| `20298094` | 12 | 1 | 2 |
| `20298095` | 13 | 1 | 1 |
| `20298096` | 10 | 0 | 1 |
| `20298097` | 11 | 0 | 1 |
| `20298098` | 11 | 0 | 0 |
| `20298099` | 11 | 0 | 1 |
| `20298100` | 11 | 0 | 1 |
| `20298101` | 14 | 0 | 1 |
| `20298102` | 11 | 0 | 0 |
| `20298103` | 11 | 0 | 1 |
| `20298104` | 13 | 1 | 1 |
| `20298105` | 13 | 0 | 2 |
| `20298106` | 12 | 0 | 1 |
| `20298107` | 11 | 1 | 1 |
| `20298108` | 11 | 0 | 1 |
| `20298109` | 13 | 1 | 1 |
| `20298110` | 11 | 1 | 1 |

## Solves

- Selected (cap 12, round-robin across traces): **8**.
- Recorded ok: **8**.
- Verified exact completes (`exact_solves==1` and not fallback): **8**.
- `exact_endgame_fallback` true: **0**.
- Diagnostic RNG seed: **0**.

### wall_ms

- min/median/mean/max: 1.1893999762833118/24.695100000826642/140.38424998580012/436.26859999494627

### last_stats.exact_seconds

- min/median/mean/max: 0.0011130999773740768/0.024609749991213903/0.14027755000279285/0.43615480000153184

### last_stats.exact_nodes

- min/median/mean/max: 5.0/257.5/2695.125/9553.0

| trace | turn | own | opp | combined | wall_ms | exact_seconds | exact_nodes | exact_solves | fallback | verified | warmup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `20298092` | 22 | 2 | 1 | 3 | 3.603799967095256 | 0.003425200004130602 | 35 | 1 | False | True | False |
| `20298093` | 22 | 3 | 2 | 5 | 41.50980000849813 | 0.041436499974224716 | 422 | 1 | False | True | False |
| `20298094` | 22 | 2 | 1 | 3 | 7.880399993155152 | 0.007783000008203089 | 73 | 1 | False | True | False |
| `20298095` | 24 | 1 | 2 | 3 | 1.1893999762833118 | 0.0011130999773740768 | 5 | 1 | False | True | False |
| `20298104` | 24 | 2 | 1 | 3 | 6.203699973411858 | 0.006105500040575862 | 93 | 1 | False | True | False |
| `20298107` | 20 | 4 | 2 | 6 | 266.3567999843508 | 0.26625639997655526 | 3194 | 1 | False | True | False |
| `20298109` | 24 | 4 | 2 | 6 | 360.0614999886602 | 0.35994590003974736 | 8186 | 1 | False | True | False |
| `20298110` | 20 | 4 | 2 | 6 | 436.26859999494627 | 0.43615480000153184 | 9553 | 1 | False | True | False |

## Limitations

Local public-state reconstruction and optional exact SearchAgent replays. One untimed warmup `choose` ran on the first selected view before recorded samples (trie ensure outside recorded walls). Not a game, not paired court, not Macondo, not a keep/revert or promotion result. Do not infer strength, move quality, or production thinking-time. Diagnostic seed 0 is not an official benchmark seed. `scores_before` is passed into PublicView because `_view` requires it; scores, winners, spreads, and post-move fields were not analyzed or written.

