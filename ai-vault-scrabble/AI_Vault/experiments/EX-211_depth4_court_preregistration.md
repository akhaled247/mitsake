---
title: EX-211 preregistration
agent_load: optional
---

# EX-211 — depth-4 rollout court vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 111; first deeper-search court — the structural Macondo gap)

## Hypothesis

Macondo's sims run ≥5 plies (`MinSimPlies: 5`) over up to 100 roots; our court is depth-2. Measured on the midgame fixture: full movegen **1.19 ms** (M-224 microbench, `scripts/profile_movegen_primitives.py`), full depth-2 decision **714 ms uncapped** — so per-trial overhead ≈ 7.4 ms, and a depth-4 trial ≈ 14–15 ms. **Depth-4 with `trials=4` (48 evals ≈ 700 ms) fits the 1200 ms cap at budget parity with the depth-2/96-trial court.** Deeper lookahead should reduce the midgame lead-bleed loss mode (M-217 timeline audit) and move the court's true edge above the ≈ +15 plateau where single-mechanism knobs have all landed.

**Primary intervention:** `search_rollout_depth=4` (rust-native ply-loop trial; depth-2 behavior bit-identical, proven by existing parity suites). Trials drop 8 → 4 to hold wall budget; k=12 unchanged.

## Court

| Parameter | Value |
| --- | --- |
| Engine / opponent | `SCRABBLE_ENGINE=rust` / `macondo-simming` (`MACONDO_CGP_BOT_TIMEOUT_SIM=1200`) |
| `search_rollout_depth` | **4** |
| `search_trials` | **4** |
| `search_candidates` | 12 · `search_candidate_pool=equity_score_union` · cap 1200 ms · legacy utility |
| Other knobs | default (`score` inner eval, no SH, no PEG-1) |

## Seeds

SC-RUN 5g: `20263771`–`20263775` (registered). Confirm 10g `20263771`–`20263780` if SC-RUN mean **> −40** (per M-222, the 5g gates crushed-regression only).

## Gates

S4 defaults. Crushed (≤ −40 or score_rate ≤ 0.15) → no confirm, fall back to depth-2 court and re-profile. significant_win on confirm (mean ≥ +8, CI lower > 0) → registry confirm on new seeds. Ambiguous → widen 20–40g or stack SH/PEG-1 on the depth-4 court in a follow-up EX.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-211-SCRUN --base-seed 20263771 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 4 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 4 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-211_scrun_20263771_5games.json --overwrite
```
