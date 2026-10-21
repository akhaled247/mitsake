# EX-179 — union depth-2 **trials=12** SC-RUN vs `macondo-simming`

**Preregistered:** 2026-10-20 (iso-wall trial budget after rust union)

## Hypothesis

Rust union depth-2 frees enough CPU to run **12** trials (single knob vs EX-178 **8**) under same ms cap → better rack samples.

## Court

EX-166 + `search_trials=12` (all else frozen).

## Seeds

SC-RUN: `20263361` … `20263364`.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-179-SCRUN --base-seed 20263361 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 12 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-179_scrun_20263361_4games.json --overwrite
```
