---
title: EX-210 preregistration
agent_load: optional
---

# EX-210 — one-in-bag world enumeration (`search_depth2_peg1_worlds`) vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 111; first big-edge mechanism after the M-222 determinism finding)

## Hypothesis

Macondo's phase router goes exact at unseen ≤ 7 and 1-PEG at unseen = 8; our court has neither — the last-tile decision (bag_count = 1, the highest-leverage ply of close games) is evaluated with 8 noisy random-rack MC trials. **EX-210 replaces that with deterministic world enumeration:** for each copy of each unseen tile t (world weight = 1/|unseen| by replication), the opponent rack is exactly `unseen − t`, our post-play draw is exactly t, and one depth-2 evaluation runs per (candidate × world) with shared samples across candidates. The unweighted mean over replicated worlds is the exact 1-PEG expectation — no rack-sampling variance at the decision that most often decides close games.

Budget parity: unseen total = 8 → 8 worlds × 12 candidates = 96 evaluations, identical to the baseline 96 MC trials. `depth2_trial_value` already assigns the remaining bag tile to our side's refill, so each world is fully deterministic after the root candidate.

**Predicted movement:** late-phase (bag ≤ 2) spread decisions swing toward optimal; per-game |spread| error at the last-tile ply ↓; panel mean ↑ vs EX-182 baseline by converting a subset of close losses. Secondary: determinism of our engine at these plies (world enumeration replaces rng draws).

## Court

EX-182 frozen kwargs + `search_depth2_peg1_worlds` (fires only when `bag_count == 1` and unseen total = opponent_rack_size + 1; all other decisions run the unchanged baseline trials). Incompatible with `pair_trial_samples`, `depth2_trial_rebalance_top_k`, `depth2_sequential_halving` (validation errors). Rust court required.

## Seeds

SC-RUN 5g: `20263761`–`20263765` (registered). Confirm 10g `20263761`–`20263770` if SC-RUN mean **> −40**.

## Gates

Same S4 thresholds. Note per M-222: 5g SC-RUN results are NOT trustworthy for strength claims in either direction — the SC-RUN exists to catch crushed regressions and gate the confirm; only the 10g confirm (or a 20–40g registry panel) can classify.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-210-SCRUN --base-seed 20263761 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-peg1-worlds --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-210_scrun_20263761_5games.json --overwrite
```
