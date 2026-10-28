---
title: EX-218 preregistration
agent_load: optional
---

# EX-218 — exchange when kept-leave beats the chosen play vs `macondo-simming`

**Preregistered:** 2026-10-27, before any EX-218 game. Runs only if EX-217 does not clear rung 13.

## Hypothesis

The Rust ladder court never chooses an exchange unless the rack has no legal play. Macondo exchanges dead leaves. **EX-218** keeps the frozen EX-182 play search, then replaces the chosen play when `leave(tiles kept)` strictly exceeds that play's equity. One flag: `search_consider_exchanges`.

## Court

EX-182 kwargs plus `--search-consider-exchanges`. Opponent `macondo-simming`. Cap 1200 ms. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

SC-RUN 5g `20263851`–`20263855`. Confirm 10g `20263851`–`20263860` if SC-RUN mean **> −40**.

## Gate

S4 defaults. Crushed → no confirm. significant_win on the 10g confirm (mean ≥ +8 and CI lower > 0) clears rung 13 for this court.

## Command

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-218-SCRUN --base-seed 20263851 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-consider-exchanges --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-218_scrun_20263851_5games.json --overwrite
```
