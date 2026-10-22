# EX-182 — rust union + candidates=12 SC-RUN vs `macondo-simming`

**Preregistered:** 2026-10-21 (session 77; one knob vs EX-178: **k=12**)

## Hypothesis

Release rust union depth-2 frees wall time to widen root pool; **candidates=12** may beat EX-167 (**−23.6** ambiguous, pre-rust).

## Court

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | 2, ms cap **1200**, k **12**, trials **8**, `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` |

## Seeds

SC-RUN: `20263411` … `20263414`. Confirm 10 if SC-RUN mean **> −40**: `20263411` … `20263420`.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-182-SCRUN --base-seed 20263411 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-182_scrun_20263411_4games.json --overwrite

.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-182 --base-seed 20263411 --games 10 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-182_nwl23_rust_union_cand12_confirm_20263411_10games.json --overwrite
```
