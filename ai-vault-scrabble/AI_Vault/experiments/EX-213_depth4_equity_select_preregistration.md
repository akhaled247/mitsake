---
title: EX-213 preregistration
agent_load: optional
---

# EX-213 — depth-4 + equity-select inner moves vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 111; the coherent Macondo-parity court, after EX-211/212 falsified max-score depth-4)

## Hypothesis

Depth-4 failed with max-score inner plies (EX-211 −21.8 ambiguous, EX-212 −45.4 crushed): greedy inner play compounds rack destruction over 4 plies. Macondo's sims run **≥5 plies with static-equity inner moves** — the coherent combination is depth-4 + equity-select inner plays. At depth-2, equity-select scored −2.8 (ambiguous, ≈ baseline); the hypothesis is that **equity inner play keeps simulated racks realistic, letting the 4-ply horizon add signal instead of noise**.

**Primary intervention (one combination, components individually documented):** `search_rollout_depth=4` + `search_trials=4` + `search_depth2_inner_eval=equity_select` on the EX-182 kwargs (k=12, union pool, cap 1200 ms). Wall: depth-4@trials=4 measured 342–474 ms/decision with equity lookups adding modest cost — well inside the cap.

## Seeds

SC-RUN 5g: `20263791`–`20263795` (registered). Confirm 10g `20263791`–`20263800` if SC-RUN mean **> −40**.

## Gates

S4 defaults; M-222 policy applies. Crushed → no confirm; the depth-4 family closes and the loop returns to the depth-2 court with Stop99-style early stopping + wider roots as the next design. Ambiguous → stack analysis per family ledger. significant_win on 10g confirm → registry confirm on new seeds → rung 13 clear path.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-213-SCRUN --base-seed 20263791 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 4 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 4 --search-candidate-pool equity_score_union --search-depth2-inner-eval equity_select --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-213_scrun_20263791_5games.json --overwrite
```
