---
title: EX-219 preregistration
agent_load: optional
---

# EX-219 — pure depth-2 trials (no depth-1 mix) vs `macondo-simming`

**Preregistered:** 2026-10-27 before the panel.

## Hypothesis

EX-217's frozen court hit the 1200 ms cap on **41%** of decisions. On a cap hit the current rollout **adds a depth-1 value into the depth-2 mean**. Those formulas are not the same number, so the argmax on cap-hit decisions is biased. **EX-219** stops at the cap and averages **only finished depth-2 trials**. Candidates with zero finished trials drop out; if every candidate is unfinished the equity-best play is kept.

## Court

EX-182 kwargs plus `--search-depth2-pure-trials`. Opponent `macondo-simming`. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

SC-RUN 5g `20263861`–`20263865`. Confirm 10g `20263861`–`20263870` if mean **> −40**.

## Gate

S4 defaults. significant_win on the 10g confirm clears rung 13 for this court.

## Command

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-219-SCRUN --base-seed 20263861 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-pure-trials --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-219_scrun_20263861_5games.json --overwrite
```
