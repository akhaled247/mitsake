# EX-201 — EX-200 engineering + PV candidate-first vs `macondo-simming`

**Preregistered:** 2026-10-24 (M-183)

## Hypothesis

Reordering depth-2 candidates to evaluate the **previous ply PV** first improves cap-path trial completion without extra ms budget.

## Court

EX-200 package + **`--search-depth2-pv-candidate-first`** (boolean). Leave-weight **0.25** unchanged.

## Seeds

SC-RUN **5g** `20263631`–`20263635`; confirm 10 if mean **> −40**.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-201 ^
  --base-seed 20263631 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-leave-weighted-rack-sample 0.25 ^
  --search-depth2-pv-candidate-first ^
  --json-out AI_Vault/experiments/bench-external/EX-201_scrun_20263631_5games.json ^
  --overwrite
```
