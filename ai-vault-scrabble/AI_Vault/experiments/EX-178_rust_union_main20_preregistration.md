# EX-178 — 20g main (rust union) vs `macondo-simming`

**Preregistered:** 2026-10-20 after 10g confirm **ambiguous** mean **+21.9** (95% CI **−54.7** to **+98.5**).

## Court

Frozen EX-178 (rust union, trials=8).

## Seeds

`20263371` … `20263390`.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-178-MAIN --base-seed 20263371 --games 20 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-178_nwl23_rust_union_main_20263371_20games.json --overwrite
```
