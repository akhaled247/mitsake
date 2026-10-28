---
title: EX-212 preregistration
agent_load: optional
---

# EX-212 — depth-4 rollout, trials=8 (wall-parity) vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 111; width arm of the depth-4 family, registered BEFORE the EX-211 confirm outcome is read)

## Hypothesis

EX-211 SC-RUN diagnostics: depth-4 @ trials=4 runs at **474 ms/decision with zero cap-hits** — half the depth-2 court's ~950 ms. Therefore **depth-4 @ trials=8 ≈ 950 ms, exact wall parity with the frozen EX-182 court**, doubling per-candidate sample width at the same clock while keeping the 4-ply lookahead. If the depth-4 signal is real, this is the strongest affordable court; Macondo's own trade (few iterations, ≥5 plies) points the same way.

**Primary intervention:** trials 4 → 8 on the depth-4 court (`search_rollout_depth=4`, `search_trials=8`, k=12, union pool, cap 1200 ms). All other knobs default.

## Seeds

SC-RUN 5g: `20263781`–`20263785` (registered). Confirm 10g `20263781`–`20263790` if SC-RUN mean **> −40**.

## Gates

S4 defaults; M-222 policy applies (5g gates crushed-regression only). significant_win on 10g confirm (mean ≥ +8, CI lower > 0) → registry confirm on new seeds → rung 13 clear path. If EX-211 (trials=4) confirm and EX-212 land in the same ≈ +15 band, the depth-4 family joins the plateau ledger and the next lever is Macondo-style early stopping (Stop99-lite) + wider roots rather than more plies.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-212-SCRUN --base-seed 20263781 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 4 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-212_scrun_20263781_5games.json --overwrite
```
