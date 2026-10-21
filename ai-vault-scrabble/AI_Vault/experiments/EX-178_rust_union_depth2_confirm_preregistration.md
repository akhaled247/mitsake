# EX-178 — 10g confirm (rust union depth-2) vs `macondo-simming`

**Preregistered:** 2026-10-20 after SC-RUN mean **+57.75** (95% CI **−21.9** to **+137.4**), 3–1.

## Court

Frozen EX-166 / EX-178 SC-RUN kwargs (union, d=2, 1200 ms, k=8, trials=8, rust).

## Seeds

`20263351` … `20263360`.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-178 --base-seed 20263351 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-178_nwl23_rust_union_confirm_20263351_10games.json --overwrite
```
