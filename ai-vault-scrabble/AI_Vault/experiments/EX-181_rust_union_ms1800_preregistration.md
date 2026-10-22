# EX-181 — rust union + ms cap 1800 SC-RUN vs `macondo-simming`

**Preregistered:** 2026-10-21 (session 77; one knob vs EX-178: **ms cap 1800**)

## Hypothesis

Rust union depth-2 is **~2.8×** faster per decision (M-75); **1800 ms** cap may complete more depth-2 trials than EX-165 (**−35.8** ambiguous on Python-era panel) without exceeding EX-178 wall budget.

## Court

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| depth | 2, ms cap **1800**, k **8**, trials **8**, `equity_score_union` |
| Engine | `SCRABBLE_ENGINE=rust` |

## Seeds

SC-RUN: `20263401` … `20263404`.

## Command

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-181-SCRUN --base-seed 20263401 --games 4 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800 --search-candidates 8 --search-trials 8 --search-candidate-pool equity_score_union --json-out AI_Vault/experiments/bench-external/EX-181_scrun_20263401_4games.json --overwrite
```
