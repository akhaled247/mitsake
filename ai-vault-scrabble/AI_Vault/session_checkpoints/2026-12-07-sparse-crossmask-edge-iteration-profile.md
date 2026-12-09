---
title: Sparse cross-mask trie-edge iteration diagnostic results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 sparse cross-mask edge iteration profile

Diagnostic-only. Prereg: `2026-12-07-sparse-crossmask-edge-iteration-preregistration.md`. Same 20 M951 `independent_sampling` control traces and one eligible mid-bag public decision per trace as `_run_m951_movegen_call_profile.py`. Timed control `best_play_profiled` vs timed treatment `best_play_sparse_mask_profiled`. Three paired AB/BA repeats per state and stage on immutable captured inputs. Sparse counters come from one later untimed `best_play_sparse_mask_counted_profiled` replay per stage. No game, Macondo, benchmark, official seed, default change, or degree/sparsity retune.

- Status: **complete**
- Candidate: **NO_CANDIDATE**
- Diagnostic RNG: **0**; pairs/stage **3**; bootstrap B **10000**, seed **0**.
- Paired stage observations: **120** / 120.
Raw JSONL: `2026-12-07-sparse-crossmask-edge-iteration-profile.jsonl` (UTF-8).

## Primary (state-median reply+own `total_elapsed_ns` treatment/control)

- Geomean of 20 state medians: **0.9923373259838537**
- Bootstrap 95% CI: **[0.9564693163483742, 1.0324110021105941]**
- Worst-state median ratio: **1.3211831158351652**
- Reply-only geomean: **1.0058455981837953**
- Own-response-only geomean: **0.9745528232911602**
- Gates: geomean<=0.9 False; CI upper<1.0 False; worst state<=1.25 False; reply geomean<=1.0 False; own geomean<=1.0 True.

| state | trace | turn | median_ratio | control_median_ns | treatment_median_ns | reply_ratio | own_ratio |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `20298091` | 12 | 0.9371365720709427 | 12364900.0 | 11587600.0 | 0.9770566169414638 | 0.9418690411944595 |
| 1 | `20298092` | 8 | 0.9533050402719785 | 8765400.0 | 8356100.0 | 1.0801952454126367 | 0.9930314718179756 |
| 2 | `20298093` | 10 | 1.0326285380909364 | 21254400.0 | 21947900.0 | 1.0015743263699668 | 1.0352447852103515 |
| 3 | `20298094` | 10 | 1.016516086751402 | 50659700.0 | 51496400.0 | 1.023594701409707 | 0.950526454909908 |
| 4 | `20298095` | 10 | 0.9874192528346207 | 4427400.0 | 4371700.0 | 0.9991676172272405 | 0.9618991298470896 |
| 5 | `20298096` | 10 | 0.9586321983780777 | 3415700.0 | 3274400.0 | 0.9828257077686837 | 0.9513791491351099 |
| 6 | `20298097` | 10 | 0.970660116721976 | 24468400.0 | 23750500.0 | 0.9869574700109052 | 0.9693090246619077 |
| 7 | `20298098` | 10 | 0.7927039376763465 | 4004900.0 | 3174700.0 | 0.8112545607634016 | 0.9305809411174426 |
| 8 | `20298099` | 10 | 0.965132209891766 | 2919600.0 | 2817800.0 | 0.9790825391697625 | 0.9602747909199522 |
| 9 | `20298100` | 10 | 1.0571883596351528 | 2072100.0 | 2190600.0 | 1.0651329180287423 | 1.0224046140195209 |
| 10 | `20298101` | 12 | 1.013898382319435 | 2194500.0 | 2225000.0 | 1.0249176400119797 | 0.9727619047619047 |
| 11 | `20298102` | 10 | 0.9873248087553744 | 1790900.0 | 1768200.0 | 1.0225159079784631 | 0.960833775889538 |
| 12 | `20298103` | 10 | 0.9831909130528325 | 18127100.0 | 17822400.0 | 1.0156014328808447 | 0.9558343539593035 |
| 13 | `20298104` | 12 | 0.9967568916053386 | 801700.0 | 799100.0 | 0.9965897166841553 | 1.0007134363852557 |
| 14 | `20298105` | 12 | 1.0610423813979277 | 5771400.0 | 6123700.0 | 0.9706513260530422 | 1.0864633810864 |
| 15 | `20298106` | 10 | 0.968324399189515 | 3898900.0 | 3775400.0 | 0.9786333400524088 | 1.0017135592283455 |
| 16 | `20298107` | 8 | 0.9950214592274678 | 2330000.0 | 2318400.0 | 0.9863167339614177 | 1.0004171301446052 |
| 17 | `20298108` | 10 | 0.9611007353799463 | 3426800.0 | 3293500.0 | 0.9688737973967176 | 0.9528256416435715 |
| 18 | `20298109` | 10 | 0.9661016949152542 | 2365900.0 | 2285700.0 | 0.9571832634350922 | 0.9895303846445641 |
| 19 | `20298110` | 8 | 1.3211831158351652 | 3593900.0 | 4748200.0 | 1.3741650967631445 | 0.8723674799332433 |

## Secondary counters

Counts come from one separate untimed treatment replay per captured stage and state; TLS counter updates are excluded from paired timing calls.

| arm | eligible sparse nodes | skipped edge checks | trie metadata bytes (logical) |
| --- | ---: | ---: | ---: |
| control | 0 | 0 | 1735236 |
| treatment | 2373064 | 22632643 | 1735236 |

## Integrity

- Best/count parity all pairs: **True**
- Cap/fallback choose fail-closed: **True**

## Limitations

Warm local mid-bag captures then isolated profiled best-play calls. No strength claim follows. Candidate source was reverted after the frozen timing gates failed; no promotion was made. Frozen degree/sparsity rule was not tuned. Diagnostic seed 0 is not an official benchmark seed. Metadata bytes are the logical vector size and exclude allocator capacity overhead.

