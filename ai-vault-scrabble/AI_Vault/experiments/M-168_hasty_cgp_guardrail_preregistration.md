# M-168 — EX-182 guardrail vs `macondo-hasty-cgp` (post Tier B engineering)

**Preregistered:** 2026-10-24

## Purpose

Regression guard after **S-TIER-B-SEARCH** code paths; **no** adoption claim. Baseline **EX-182** kwargs (no margin weight, no trial rebalance).

## Seeds

**5g** `20263611`–`20263615` (`benchmark-seeds.md`).

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id M-168 ^
  --base-seed 20263611 ^
  --games 5 ^
  --macondo-opponent macondo-hasty-cgp ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/bench-external/M-168_guardrail_hasty_cgp_20263611_5games.json ^
  --overwrite
```
