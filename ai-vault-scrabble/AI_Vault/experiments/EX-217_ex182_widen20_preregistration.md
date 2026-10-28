---
title: EX-217 preregistration
agent_load: optional
---

# EX-217 — 20-game widen of the frozen EX-182 court vs `macondo-simming`

**Preregistered:** 2026-10-27, before the panel. Seeds were already reserved as the M-115 registry block and have not been used.

## Hypothesis

EX-182's 10g confirm was **+15.3** (CI −58.7..+89.3), ambiguous with mean > 0. S4 says that result widens to 20–40 games on **new** seeds rather than another knob. Every later mechanism (EX-206–EX-216) was equal or worse. This panel measures the frozen court only.

## Court

`SCRABBLE_ENGINE=rust`, `macondo-simming`, depth 2, cap 1200 ms, candidates 12, trials 8, `equity_score_union`, `max_score` reply, legacy utility. No inner-eval, halving, PEG-1, Stop99, or reply-topk. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

`20263821`–`20263840` (20 games).

## Gate

**significant_win:** mean ≥ +8 and 95% CI lower > 0 → rung 13 cleared on this prefix. Then a further new-seed confirm before champion-default adoption.
**Otherwise:** rung stays blocked. Do not change this court's definition after seeing the JSON.

## Command

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-217 --base-seed 20263821 --games 20 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-217_20263821_20games.json --overwrite
```
