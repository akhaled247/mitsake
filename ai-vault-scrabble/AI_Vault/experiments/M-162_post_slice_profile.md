# M-162 — Post–Tier B engineering profile (vs M-130/M-133)

**Git:** `4818b79` (dirty)  
**JSON:** `M-162_profile_union_cap_hits_ex182.json` (EX-182 kwargs, no new knobs)

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py ^
  --self-play-decisions 24 ^
  --json-out AI_Vault/experiments/M-162_profile_union_cap_hits_ex182.json
```

## Self-play vs M-133 (slice C baseline)

| Metric | M-133 | M-162 | Δ |
| --- | ---: | ---: | ---: |
| Cap-hit fraction | **0.9565** (22/23) | **1.00** (24/24) | +4.3 pp* |
| Mean rollout ms / dec | **5800** | **13867** | +139% |
| Wall seconds | **133.4** | **332.8** | +149% |

\*M-162 run used **24** decisions with **24** cap-hits; M-133 had **23** decisions — treat as same binding cap regime, not a throughput win.

## Read

Engineering knobs (`match_margin_weight`, `trial_rebalance`) are **opt-in**; this profile confirms default EX-182 path unchanged. Strength attribution belongs to **EX-198** / **EX-199** panels.
