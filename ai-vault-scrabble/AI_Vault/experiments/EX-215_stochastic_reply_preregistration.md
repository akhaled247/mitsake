---
title: EX-215 preregistration
agent_load: optional
---

# EX-215 — stochastic top-K equity reply (rollout-model repair) vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 113; first rollout-model-repair EX after the EX-206→214 campaign)

## Hypothesis

The depth-2 rollout models the opponent reply as ONE deterministic policy (max score). M-208 measured the real Macondo reply matches max_score **0.0%** and max_equity **4.55%** — the true reply is never the argmax of any single cheap metric, because simming's real move comes from its own simulation. Modeling the reply as a **distribution** — softmax over the top-K static-equity plays — covers the true reply's value impact instead of missing it systematically.

**Primary intervention:** `search_depth2_reply_topk=4` + `search_depth2_reply_tau=10.0` on the EX-182 frozen court (depth-2, k=12, trials=8, union pool, cap 1200 ms, legacy utility). Per trial, the reply is sampled ∝ exp(static_equity/τ) from the top-4 plays; the sampled reply's score is charged and its board drives the counter. The counter stays deterministic max-score (single intervention: reply policy only).

Constants are preregistered, NOT fitted: K=4 (covers the plausible reply set without exploding cost), τ=10 (a typical equity spread between top replies; no offline calibration — M-209's lesson). Cost: top-4 gen ≈ best-1 gen (scan-time top-K bookkeeping) ⇒ budget parity.

## Seeds

SC-RUN 5g: `20263811`–`20263815` (registered). Confirm 10g `20263811`–`20263820` if SC-RUN mean **> −40**.

## Gates

S4 defaults; M-222 policy (5g gates crushed-regression only). If ambiguous → the model-repair track continues with per-ply residual re-sampling; if significant_win on the 10g confirm → registry confirm on new seeds → rung 13 clear path. If crushed → reply-distribution repair falsified at these constants; document and pivot to the M-115 registry panel.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-215-SCRUN --base-seed 20263811 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-reply-topk 4 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-215_scrun_20263811_5games.json --overwrite
```
