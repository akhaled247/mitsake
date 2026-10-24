# EX-190-D — EX-190 court simming diagnostic (regression only)

**Preregistered:** 2026-10-23 (M-115; runs only if EX-190 promotion SC-RUN mean **> −40**)

## Purpose

**Diagnostic** stress vs `macondo-simming` — not a promotion claim. Same search kwargs as **EX-190** (`trials=10`, EX-182 court).

## Court

Identical to `EX-190_nwl23_hasty_cgp_trials10_preregistration.md` treatment row; opponent **`macondo-simming`**.

## Seeds

SC-RUN 4g: `20263511` … `20263514` (`base_seed` `20263511`).

## Environment

```text
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
```

## Command

```text
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-190-D-SCRUN --base-seed 20263511 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 10 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-190-D_scrun_20263511_4games.json --overwrite
```

## Gates

Label results **diagnostic**; no adoption; no confirm panel.
