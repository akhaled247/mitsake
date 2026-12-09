---
title: Bag-empty ID exact diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 bag-empty ID exact profile

Diagnostic-only. Prereg: `2026-12-07-bag-empty-id-exact-preregistration.md`. Isolated native wheel; `mitsake/.venv` `.pyd` not overwritten. No games, Macondo process, `benchmark.py`, paired court, official seed, engine default change, or pytest-as-court. Artifacts omit racks, boards, moves, words, notation, winners, spreads, and M951 game scores. Solver `score_diff` is in-memory on the 8 reference positions only.

- Status: **GO_FURTHER_DIAGNOSTIC**
- Candidate: **bag_empty_id_exact_serial**
- Diagnostic RNG: **0**; threshold **6**; treatment deadline **5000** ms; overrun **5250.0** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **290** / 290.
- Isolated site: `C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site`.
- Native module: `C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site\scrabble_native\__init__.py`.

## JSONL audit note (follow-up; JSONL not rewritten)

Recomputed from raw `2026-12-07-bag-empty-id-exact-profile.jsonl` only (`record_type=solve`, `warmup=false`, arms control/treatment, `wall_ms` present). Timed rows **290** (145 control + 145 treatment; 8 R* × 5 × 2 = 40 + 21 T* × 5 × 2 = 210). Integrity gates 1–6 all **True**; JSONL `summary.status` remains **GO_FURTHER_DIAGNOSTIC**. No criterion change.

| Gate | Result | Support |
| --- | --- | --- |
| 1. 100% legal both arms | **True** | legal True **290**/290; False **0** |
| 2. Treatment legal every timed call | **True** | treatment legal **145**/145 |
| 3. No treatment wall > 5250 ms | **True** | `clock_overrun` count **0**; max treatment wall_ms **5002.319** |
| 4. 290/290 timed | **True** | 290 solve rows |
| 5. R* control exact complete; R* regret all 0 | **True** | 40/40 control `exact_solves==1`, fallback **0**, `complete`; 40/40 pair_integrity `regret==0` |
| 6. T* descriptive only — no oracle | **True** | 0 target solve `score_diff` fields; 0 target pair_integrity regret/agreement fields |

Primary T* wall geomean/CI/worst and secondary `target_cpu` geomean/CI recomputed from JSONL match the tables already in this file (6-decimal rounding). `target_nodes` remains **undefined** (control T* nodes non-positive). Applied status unchanged.

## Integrity

- Legal actions 100%: **True**
- Treatment legal every call: **True**
- Treatment clock overrun count: **0**
- Timed records: **290** / 290
- Reference control exact complete: **True**
- Reference regret all zero: **True**
- Gates 1-6: **True**

## Primary descriptive (Reference R* wall treatment/control)

- Geomean of position medians: **0.605324**
- Bootstrap 95% CI: **[0.300524, 1.452402]**
- Worst position median: **6.711969**
- ratio_undefined: **False**

| position_id | trace | turn | median_ratio |
| ---: | --- | ---: | ---: |
| R0 | `20298092` | 22 | 0.312696 |
| R1 | `20298093` | 22 | 2.078750 |
| R2 | `20298094` | 22 | 0.500431 |
| R3 | `20298095` | 24 | 0.348972 |
| R4 | `20298104` | 24 | 0.491832 |
| R5 | `20298107` | 20 | 6.711969 |
| R6 | `20298109` | 24 | 0.167564 |
| R7 | `20298110` | 20 | 0.287078 |

## Primary descriptive (Target T* wall treatment/control)

- Geomean of position medians: **18.559334**
- Bootstrap 95% CI: **[12.144377, 27.182893]**
- Worst position median: **63.267414**
- ratio_undefined: **False**

| position_id | trace | turn | median_ratio |
| ---: | --- | ---: | ---: |
| T0 | `20298091` | 22 | 21.201818 |
| T1 | `20298091` | 24 | 30.240707 |
| T2 | `20298092` | 18 | 32.494058 |
| T3 | `20298092` | 20 | 63.267414 |
| T4 | `20298094` | 18 | 8.265838 |
| T5 | `20298094` | 20 | 19.944258 |
| T6 | `20298095` | 22 | 28.445539 |
| T7 | `20298096` | 18 | 14.277995 |
| T8 | `20298097` | 20 | 5.900304 |
| T9 | `20298099` | 20 | 37.222313 |
| T10 | `20298100` | 20 | 17.033508 |
| T11 | `20298101` | 26 | 1.514404 |
| T12 | `20298103` | 20 | 23.464376 |
| T13 | `20298104` | 22 | 43.581171 |
| T14 | `20298105` | 22 | 41.947891 |
| T15 | `20298105` | 24 | 6.158289 |
| T16 | `20298106` | 22 | 6.172940 |
| T17 | `20298107` | 18 | 7.391635 |
| T18 | `20298108` | 20 | 22.394790 |
| T19 | `20298109` | 22 | 58.551765 |
| T20 | `20298110` | 18 | 55.214533 |

## Secondary (descriptive)

- reference_cpu: geomean **na** CI [na, na] undefined=True
- target_cpu: geomean **18.475368** CI [12.093104, 26.960469] undefined=False
- reference_nodes: geomean **2.325627** CI [0.941423, 5.530270] undefined=False
- target_nodes: geomean **na** CI [na, na] undefined=True

## T* descriptive (from JSONL audit)

Treatment-only on the 21 target positions × 5 repeats = **105** timed rows. Control T* is depth-2 SIM; treatment/control node ratios are undefined and are not a quality claim. Walls are not compute-matched.

### Completed-depth distribution (T* treatment)

| completed_depth | count |
| ---: | ---: |
| 0 | 10 |
| 2 | 50 |
| 3 | 10 |
| 4 | 5 |
| 6 | 11 |
| 7 | 14 |
| 8 | 5 |
| **total** | **105** |

Per-position median `completed_depth`: T0 2; T1 4; T2 2; T3 7; T4 0; T5 2; T6 3; T7 2; T8 7; T9 2; T10 8; T11 6; T12 3; T13 2; T14 2; T15 6; T16 7; T17 0; T18 2; T19 2; T20 2.

### Slowroll stop counts (T* treatment)

`slowroll_stop` / `stop_reason`:

| stop | count |
| --- | ---: |
| none | 10 |
| consecutive_pv | 19 |
| sure_win_out | 0 |
| deadline | 76 |
| **total** | **105** |

### Greedy leaves (T* treatment)

Across 105 rows: sum **519672**, median **4614**, min **3**, max **13906**.

Per-position median `greedy_leaves`: T0 5703; T1 7753; T2 4657; T3 4614; T4 2129; T5 5590; T6 5926; T7 2247; T8 3; T9 13737; T10 1066; T11 8; T12 6085; T13 13218; T14 4571; T15 452; T16 337; T17 3291; T18 3601; T19 8188; T20 11384.

### Fallback / completion (T* treatment)

| class | count |
| --- | ---: |
| complete | 29 |
| fallback | 10 |
| incomplete-but-not-fallback (deadline after iteration) | 66 |
| **total** | **105** |

Complete 29 equals slowroll `none` 10 + `consecutive_pv` 19. Deadline 76 equals fallback 10 + incomplete-not-fallback 66.

### Treatment wall / CPU / work (T*)

Wall: existing primary T* table verified against JSONL position-median treatment/control ratios. Geomean **18.559334**, CI **[12.144377, 27.182893]**, worst **63.267414**, `ratio_undefined=False`.

CPU: secondary `target_cpu` verified. Geomean **18.475368**, CI **[12.093104, 26.960469]**, undefined=False.

Work: `target_nodes` ratio **undefined** because control T* node medians are non-positive (depth-2 SIM `exact_nodes`). Treatment-arm nodes on 105 rows: sum **1932777**, median **18854**, min **1904**, max **47276**. Per-position median treatment nodes: T0 16830; T1 25836; T2 19293; T3 47276; T4 11078; T5 22641; T6 20129; T7 9014; T8 8920; T9 30254; T10 12017; T11 1904; T12 20961; T13 32194; T14 20978; T15 5161; T16 4886; T17 12778; T18 13862; T19 26798; T20 26241.

## Go / no-go

GO_FURTHER_DIAGNOSTIC is local mechanism support only: not keep/revert, not Macondo, not champion, not Moves/Sec, not spread. Any later production proposal needs a separate preregistration, unused official seeds, and seeded Macondo validation. This screen authorizes none of those.

- Applied status: **GO_FURTHER_DIAGNOSTIC**

## Limitations

Serial ID under-approximates Macondo thread/parallel endgame. Control T* uses a 6000 ms SIM cap; treatment uses 5000 ms. Walls are not compute-matched. T* has no oracle. Combined-14 deadline + best-so-far is expected and is not an exact-minimax claim.

