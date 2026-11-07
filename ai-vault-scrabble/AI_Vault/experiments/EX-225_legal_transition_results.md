---
title: EX-225 legal-state transition results (screen complete)
agent_load: optional
---

# EX-225: rules-correct sampled transitions

Preregistration: `EX-225_legal_transition_preregistration.md`. Code is HEAD `24f491e` plus uncommitted EX-225 implementation and diagnostic. The preregistered screen used Rust depth 2, 1200 ms cap, candidates 12, trials 8, `equity_score_union`, `inner_eval=score`, `depth2_transition=legal_state`, max-score replies, uniform racks, spread objective, score-sacrifice guard on, exact threshold 6.

Screen seeds 20264006–20264010: mean spread **-39.2** (95% CI **-120.14 to +41.74**), score rate **0.20** (1–4), no truncation. Not crushed under the preregistered rule (mean > -40 and rate > .15); proceed to the registered 20-game confirm, with no threshold adjustment. Panel wall time 1497.39s. Search cap hits **13/59 = .2203**, full trials 8022, fallback trials 378, mean search 834.4ms/decision. Exact solves 2 / 10,335 nodes / .525s. Posterior diagnostics zero. Artifact: `bench-external/EX-225_scrun_20264006_5games.json`; reported git HEAD `24f491e`, dirty implementation disclosed.

Exact screen command from `mitsake`:

```powershell
$env:SCRABBLE_ENGINE='rust'; $env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'; $env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-225 --macondo-opponent macondo-simming --base-seed 20264006 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-transition legal_state --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-225_scrun_20264006_5games.json --overwrite
```

Panel screen sequence: +116, -84, -61, -126, -41. All five screen timelines are captured in `traces/EX-225-screen-timeline.jsonl`. The fresh hasty-cgp guardrail completed on `20264026`–`20264030`: mean **+79.2** (95% CI **-1.95 to +160.35**), score rate **.80**, 4–1, no collapse. All five guardrail timelines are captured in `traces/EX-225-guardrail-timeline.jsonl`.

## Confirm

The preregistered 20 games `20264006`–`20264025` completed with mean spread **-39.2** (95% CI **-90.82 to +12.42**), score rate **.35**, 7 wins / 13 losses, no truncation. **Ambiguous; rung 13 stays uncleared.** This is not significant_loss because CI upper is positive. Runtime **3514.93s**; cap hits **64/239 = .2678**, full trials 29,901 / fallbacks 2,827, mean search 914.5ms/decision; exact threshold6: 7 solves, 4,216 nodes, .292s; posterior diagnostics zero. JSON `bench-external/EX-225_confirm_20264006_20games.json`, dirty implementation on reported HEAD `24f491e`.

Exact confirm command (same court as screen; 20 games and confirm output):

```powershell
$env:SCRABBLE_ENGINE='rust'; $env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'; $env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-225 --macondo-opponent macondo-simming --base-seed 20264006 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-transition legal_state --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-225_confirm_20264006_20games.json --overwrite
```

All 20 confirm timelines are captured in `traces/EX-225-confirm-timeline.jsonl`; the 20 main, 5 screen, and 5 guardrail aggregates all passed seed, `legal_state`, depth/trial/candidate, and game-over validation. This does not change the ambiguous disposition.

## Confirm replay patterns

The confirm replay is nondeterministic relative to its panel, so these rows locate risks and do not replace the canonical results. Large opponent scoring turns include CURLIEST 149 (seed 20264020, turn 9), SuNDERED 149 (seed 20264015, turn 10), VERDINS 108 (seed 20264008, turn 19), JAcOBINS 107 (seed 20264018, turn 15), and JOYANCEs 104 (seed 20264011, turn 6). The largest early examples FAThEAd 100 (seed 20264009, turn 2) and HYPERONS 92 (seed 20264017, turn 4) show opening threat remains. These are raw score events, not all seven-tile bingos. The root rules transition fix did not remove opponent word threats; consider a different preregistered mechanism next.