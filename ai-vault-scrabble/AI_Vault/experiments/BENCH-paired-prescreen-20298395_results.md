# Paired pre-screen 20298395 — compact-maxscore-dedup

Internal frozen-heuristic pre-screen only. Not Macondo. Not promotion.

## Command

`mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-compact-maxscore-dedup-candidate.zip --base-seed 20298395 --games 40`

No `--overwrite`. Exit **0**. Wall ~1297.8 s. Stderr empty.

## Lifecycle

Paired row `20298395`–`20298434` → runner set **INVOKED_RETIRED** then **CONSUMED**. Supplemental root `20298435`–`20298474` remains **RESERVED_NOT_INVOKED**. Next unused official seed **20298475**.

## Metrics (summary JSON)

| Metric | Value |
| --- | --- |
| Moves/Sec baseline | 210480.40276594204 |
| Moves/Sec candidate | 225942.63717238797 |
| Geometric Moves/Sec ratio | **1.072603378689549** |
| Moves/Sec 95% CI | **[1.0336313206685415, 1.1130448400423076]** |
| Geometric game-wall ratio | **0.9965065378855683** |
| Game-wall 95% CI | **[0.989554686294751, 1.0035072278490496]** |
| Outcome identity | **40/40** (`outcome_a` equal; all `outcome_delta` 0) |
| Spread identity | **40/40** (`spread_a` equal; all `spread_delta` 0) |
| Heuristic score_rate (both arms) | **0.4** (16-0-24; 95% CI **0.246** to **0.554**) |
| Mean spread (both arms) | **−15.75** (95% CI **−48.61** to **+17.11**) |
| Paired score_rate / spread delta | 0.0, CI [0.0, 0.0] |

## Prereg gates (unchanged after results)

- Primary legal-play CI lower **> 1.00**: **PASS** (1.03363).
- Game-wall CI upper **< 1.00**: **FAIL** (1.00351 includes 1).
- 40/40 outcome/spread: **PASS**.

Keep **FAIL** on the wall guardrail (inconclusive wall; throughput CI did not include 1). No revert applied this session (owner: no reset). No root `benchmark.py`. No commit.

## Artifacts

- `BENCH-paired-prescreen-20298395.json`
- `BENCH-paired-prescreen-20298395_40games_baseline.json`
- `BENCH-paired-prescreen-20298395_40games_candidate.json`
