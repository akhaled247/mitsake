# M-139 — M-99 trace harvest batch

**Git:** `4818b79` (harvest run)  
**Artifact:** `traces/M-139-batch.jsonl` (**24** rows)

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py ^
  --panel-json AI_Vault/experiments/bench-external/EX-184_nwl23_rust_union_cand12_main_20263421_20games.json ^
  --harvest-id M-139 ^
  --jsonl-out AI_Vault/experiments/traces/M-139-batch.jsonl ^
  --max-loss-games 4 ^
  --max-positions-per-game 6 ^
  --overwrite
```

**Stdout:** `traces/M-139_harvest_stdout.txt` → `wrote 24 rows`.

## Loss seeds (EX-184 main, M-101 scale)

| Seed | game_index |
| --- | ---: |
| `20263421` | 0 |
| `20263422` | 1 |
| `20263423` | 2 |
| `20263425` | 3 |

## Aggregate diagnostics (24 positions)

| Metric | Value |
| --- | ---: |
| `depth2_cap_hit` fraction | **1.00** (24/24) |
| Mean `rollout_elapsed_ms` | **8365** |
| Median `bag_count` | **63** |

All rows on frozen EX-182 court (`max_score` reply, union k=12, trials=8, ms=1200).

## Script fix

`m99_trace_harvest.py`: resolve `--panel-json` before `relative_to(ROOT)` so relative CLI paths do not abort after full-game replay.
