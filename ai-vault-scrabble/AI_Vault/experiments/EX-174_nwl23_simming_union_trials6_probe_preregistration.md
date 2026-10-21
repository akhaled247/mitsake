# EX-174 — optional SC-RUN probe: union + **trials=6** vs `macondo-simming`

**Preregistered:** 2026-10-20 (session 75, contingency M-56)

**Scope:** SC-RUN only (4g); no ladder clear claim. Compare to **EX-170** long-8 probe.

## Court

Same as **EX-170** — `search_trials=6`, EX-162 union baseline.

## Seeds

SC-RUN: `20263341` … `20263344`.

## Commands

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-174-SCRUN --base-seed 20263341 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 8 --search-trials 6 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-174_scrun_20263341_4games.json --overwrite
```
