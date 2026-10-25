# M-133 — Post–slice C profile delta (vs M-130)

**Session:** S-RUNG13-SERIAL-B / M-133 (2026-10-24)  
**Git:** `4818b79` (dirty; includes M-132 pool hoist)  
**Baseline:** `M-130_cap_hit_baseline_pre_slice_c.md` + `M-130_profile_*.json`  
**Treatment:** M-132 `search_choose_depth2` opponent-pool hoist

## Commands (evidence)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'

.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py ^
  --self-play-decisions 24 ^
  --json-out AI_Vault/experiments/M-133_profile_union_cap_hits_ex182.json

.\.venv\Scripts\python.exe scripts/profile_midgame_cap_hit_m118.py ^
  --overwrite --json-out AI_Vault/experiments/M-133_profile_midgame_cap_hit.json

.\.venv\Scripts\python.exe scripts/build_cap_hit_runs_bar_chart.py
# → diagnostics/cap_hit_runs_catalog.html (47 bars, exit 0)
```

## Before / after (M-130 → M-133)

### Trace rerun @ 1200 ms (frozen views)

| Segment | M-130 | M-133 | Δ cap-hit (pp) | Δ mean rollout ms |
| --- | ---: | ---: | ---: | ---: |
| Opening (idx 0–7) | **1.00** (8/8) | **1.00** (8/8) | 0 | 5408 → **4941** (−8.6%) |
| Midgame (idx 8+) | **1.00** (16/16) | **0.933** (14/15) | **−6.7** | 6401 → **7651** (+19.5%)* |
| **All trace** | **1.00** (24/24) | **0.957** (22/23) | **−4.3** | 6070 → **6709** (+10.5%)* |

\*Midgame/all trace mean rollout ms rose on this run while cap-hit fraction fell — fewer cap-bound fallbacks but longer partial depth-2 trials (`after_one_greedy` shows **+4** full trials vs M-130). Trace **collect** length **23** vs M-130 **24** (game ended one ply earlier on replay); compare cap-hit fractions with that caveat.

### Self-play live (same seed)

| Metric | M-130 | M-133 | Δ |
| --- | ---: | ---: | ---: |
| Cap-hit fraction | **0.9565** (22/23) | **0.9565** (22/23) | 0 |
| Wall seconds | **157.59** | **133.40** | **−15.4%** |
| Mean rollout ms / dec | **6852** | **5800** | **−15.4%** |

### One-shot fixtures (`profile_union_court_cap_hits.py`)

| Fixture | M-130 wall (s) | M-133 wall (s) | Δ wall | Cap hit | Full trials Δ |
| --- | ---: | ---: | ---: | --- | ---: |
| `opening_seed7` | 6.812 | **6.415** | **−5.8%** | yes / yes | 15 → 15 |
| `after_one_greedy_opening` | 4.445 | **3.612** | **−18.7%** | yes / yes | 22 → **26** |
| `empty_bag_8_rack_tiles` | 0.389 | 0.394 | +1.3% | no / no | 64 → 64 |
| **Midgame 12-plies** (M-118 script) | 9.384 | **6.630** | **−29.3%** | yes / yes | — |

Moves unchanged on union fixtures (notations match M-130).

## Plan checkpoint (after M-133)

| Criterion | Threshold | Result |
| --- | --- | --- |
| Trace cap-hit drop | **≥ 5 pp** vs M-130 | **Marginal** — **−4.3 pp** on all-trace (n 23 vs 24); **−6.7 pp** on midgame segment only |
| Fixture wall reduction | **≥ 10%** vs M-130 | **PASS** — `after_one_greedy` **−18.7%**, midgame 12-plies **−29.3%**, self-play wall **−15.4%** |

**Disposition:** **Proceed to EX-196 track (M-134+)** — fixture/self-play wall gains meet the plan **OR** branch; cap-hit remains **~96%** on trace/self-play (throughput slice C did not clear the court of cap pressure).

## Artifacts

| File | Role |
| --- | --- |
| `M-133_profile_union_cap_hits_ex182.json` | Post–slice C union profile |
| `M-133_profile_midgame_cap_hit.json` | Trace segments + midgame fixture |
| `diagnostics/cap_hit_runs_catalog.html` | Includes M-130 + M-133 profile bars |
