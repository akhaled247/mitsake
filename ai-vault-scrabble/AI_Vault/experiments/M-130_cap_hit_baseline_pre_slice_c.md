# M-130 — Cap-hit baseline (pre–throughput slice C)

**Session:** S-RUNG13-SERIAL-B / M-130 (2026-10-24)  
**Git:** `4818b79` (dirty tree)  
**Frozen court:** EX-182 — rust depth-2, **1200 ms** cap, k=**12**, trials=**8**, `equity_score_union`, `max_score` reply, `legacy` utility, **no** equity-gap gate.

## Commands (evidence)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'

.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py ^
  --self-play-decisions 24 ^
  --json-out AI_Vault/experiments/M-130_profile_union_cap_hits_ex182.json

.\.venv\Scripts\python.exe scripts/profile_midgame_cap_hit_m118.py ^
  --overwrite --json-out AI_Vault/experiments/M-130_profile_midgame_cap_hit.json

.\.venv\Scripts\python.exe scripts/build_cap_hit_runs_bar_chart.py
# → AI_Vault/experiments/diagnostics/cap_hit_runs_catalog.html (exit 0)
```

## Cap-hit fractions (primary baseline for M-133)

| Context | Decisions | Cap-hit fraction | Mean rollout ms / decision | Rust path |
| --- | ---: | ---: | ---: | --- |
| **Trace — opening** (idx 0–7) | 8 | **1.00** (8/8) | **5407.6** | 8/8 |
| **Trace — midgame** (idx 8–23) | 16 | **1.00** (16/16) | **6400.6** | 16/16 |
| **Trace — all** (frozen rerun @ 1200 ms) | 24 | **1.00** (24/24) | **6069.6** | 24/24 |
| **Self-play live** (`sample_opening.json`, seed 20263241) | 23 | **0.9565** (22/23) | **6851.7** | 23/23 |

**Three one-shot fixtures** (`profile_union_court_cap_hits.py`):

| Fixture | Cap hit? | Rollout ms | Wall s |
| --- | --- | ---: | ---: |
| `opening_seed7` | yes | 6811.5 | 6.81 |
| `after_one_greedy_opening` | yes | 4445.0 | 4.44 |
| `empty_bag_8_rack_tiles` | no | 389.5 | 0.39 |
| **Aggregate** | **0.6667** (2/3) | — | — |

**Midgame one-shot** (`midgame_after_12_plies_ex182`, 12 plies): cap-hit **yes**, rollout **9384.2 ms**, wall **9.38 s**, rust **1/1**.

## vs prior vault (orientation only)

| Metric | M-110 / M-118 (2026-10-23) | M-130 (this run) |
| --- | ---: | ---: |
| Trace all @ 1200 ms | **0.625** (M-118) | **1.00** |
| Self-play 24-dec cap-hit | **0.7083** (M-110) | **0.9565** (23 dec, game over) |
| Fixtures 3-pack | **0.3333** (1/3) | **0.6667** (2/3) |

Same scripts and court kwargs; higher fractions and longer rollout ms at **`4818b79`** reflect the current dirty rust/search tree — **not** a protocol change. **M-133** must compare post–slice C against **these** JSON paths, not M-118 numbers.

## Artifacts

| File | Role |
| --- | --- |
| `M-130_profile_union_cap_hits_ex182.json` | Self-play + 3 fixtures |
| `M-130_profile_midgame_cap_hit.json` | Trace segments + midgame fixture |
| `diagnostics/cap_hit_runs_catalog.html` | Catalog incl. profile + panel bars |

## Gate

- Measure-only: **no code changes**
- `build_cap_hit_runs_bar_chart.py` exit **0** — **PASS**
