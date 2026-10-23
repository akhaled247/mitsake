# EX-186 — EX-182 court + ms cap 1500 vs `macondo-simming`

**Preregistered:** 2026-10-22 (session G / M-96)

## Hypothesis

Rust union depth-2 may use extra wall under **1500 ms** cap (iso-wall vs EX-182 @ 1200) without a new candidate/trial knob.

## Court

Frozen **EX-182** except `search_rollout_depth_ms_cap=**1500**`.

## Seeds

SC-RUN: `20263461` … `20263464` (4g). STOP mean ≤ **−40**.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-186-SCRUN --base-seed 20263461 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1500 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-186_scrun_20263461_4games.json --overwrite
```
