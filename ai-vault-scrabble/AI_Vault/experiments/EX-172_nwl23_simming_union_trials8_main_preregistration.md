# EX-172 — main **20g** if EX-171 confirm **ambiguous**

**Preregistered:** 2026-10-19 (session 75, contingency)

## Rationale

EX-171 confirm **ambiguous** → same frozen court as EX-171; extended sample for `classify_prefix_panel` on 20g (EX-149 pattern).

## Court

Identical to **EX-171** / **EX-166** (union + trials=8, depth-2 @ 1200 ms, k=8).

## Seeds

Main: `20263311` … `20263330` (20 games).

## STOP

Do **not** run unless EX-171 10g gate is **ambiguous** (not crushed, not significant_win).

## Gates

`classify_prefix_panel` on 20g; report **mean spread (95% CI)**.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='900'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-172 --base-seed 20263311 --games 20 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-172_nwl23_simming_union_trials8_main_20263311_20games.json --overwrite
```
