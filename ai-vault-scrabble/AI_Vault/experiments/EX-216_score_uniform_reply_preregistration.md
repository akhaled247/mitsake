---
title: EX-216 preregistration
agent_load: optional
---

# EX-216 — uniform top-4 score reply vs `macondo-simming`

**Preregistered:** 2026-10-27 (before any EX-216 panel). Follows EX-215's ambiguous confirm, where equity top-K was **not cleanly tested** (cap-hit **0.4483**).

## Hypothesis

EX-215's softmax over top-4 **static equity** replies spent the 1200 ms budget (mean 1120 ms/decision, cap-hit 45%), so many trials fell back to depth-1. The distribution idea was confounded with clock starvation. **EX-216 keeps K=4 but ranks by score only and samples uniformly** — no leave lookup per reply candidate. Predicted: cap-hit fraction drops below 0.25 and mean spread is not crushed relative to the EX-182 band.

This is a new mechanism (score pool + uniform), not a retune of EX-215's τ.

## Court

EX-182 frozen kwargs + `search_depth2_reply_topk=4` + `search_depth2_reply_score_uniform`. Depth 2, k=12, trials=8, union pool, cap 1200 ms. Opponent `macondo-simming`. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

SC-RUN 5g: `20263841`–`20263845`. Confirm 10g `20263841`–`20263850` if SC-RUN mean **> −40**.

## Gates

S4 defaults. M-222: 5g only gates a crush. significant_win needs confirm mean ≥ +8 and 95% CI lower > 0.

## Command

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-216-SCRUN --base-seed 20263841 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-reply-topk 4 --search-depth2-reply-score-uniform --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-216_scrun_20263841_5games.json --overwrite
```
