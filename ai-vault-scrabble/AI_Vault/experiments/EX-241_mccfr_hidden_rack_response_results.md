# EX-241 results: MCCFR hidden-rack response search

## Disposition

**Rejected for strength; rung 13 remains blocked.** The 10-game treatment confirm was a significant loss on the exploration court: mean spread **-47.4** (95% CI **-81.64 to -13.16**), score rate **0.10**, 1-9. Matched EX-182 control averaged **+7.4** (95% CI **-29.86 to +44.66**), score rate **0.40**, 4-6. Treatment minus control was **-54.8** (approx. 95% Welch CI **-109.06 to -0.54**, df 17.87). This is a mechanism rejection, not a rung promotion result.

The 5-game treatment screen was not crushed: **+19.6** (95% CI **-22.33 to +61.53**), score rate **0.60**, 3-2. Control screen: **-27.0** (95% CI **-164.47 to +110.47**), score rate **0.40**, 2-3. The screen led to both preregistered confirm arms. Treatment hasty-cgp guardrail: **+51.4** (95% CI **-100.97 to +203.77**), score rate **0.60**, 3-2; no collapse.

## Search diagnostics

Treatment-confirm panel telemetry reports 112 CFR+ strategy decisions and 5,479 completed iterations, with 273,576 opponent-response visits, 3,683 information sets, mean root-strategy entropy 1.6686, and no fallback decisions. Mean search time was 5,789 ms/decision and mean depth-2 cap-hit fraction was 0.951. The treatment screen averaged 5,901 ms/decision with 0.968 cap hits; the treatment guardrail averaged 5,909 ms with 0.968 cap hits. The treatment consumed nearly the full exploration allowance without improving the matched baseline.

Control-confirm mean search time was 6,211 ms/decision and mean cap-hit fraction 0.578; control screen values were 5,982 ms and 0.535. The control-screen raw JSON predates a diagnostics-only correction and incorrectly reports ordinary rollout trials in its `mccfr_iterations_total` field. The feature flag is false in that arm and the corresponding MCCFR response, information-set, and entropy counters are zero. Control-confirm telemetry was captured after the correction and correctly reports zero MCCFR activity.

## Timeline forensics

Same-seed replays are stored at `traces/EX-241-{treatment-screen,control-screen,treatment-confirm,treatment-guardrail,control-confirm}.jsonl`; all 35 games were replayed successfully. Panel JSON is authoritative for strength; replay choices diverge from wall-clock panels and are diagnostic only. Treatment-confirm replay mean was **+15.5**, with MAE **99.5** and signed replay-minus-panel mean **+62.9**. Control-confirm replay mean was **+6.7**, with MAE **51.3** and signed replay-minus-panel mean **-0.7**. The difference confirms that timeline replays are a noisy diagnostic and must not replace panel results.

The treatment confirms' same-seed replay illustrates persistent opponent bingo exposure in losing panel examples: seed 20264427 faced PELORIA (81) and OVEREASY (78); seed 20264431 faced FINISHED (71) and ECONOMIZINGS (98); seed 20264433 faced DARKNESS (92) and WEDELNS (90); seed 20264434 faced UNWILLED (71), THENAGES (86), and EMBOSOM (95). The control replay also shows large replies across racks, including LEFTIST (86), UNDERACT (74), TOILETRY (74) on seed 20264436 and TEPEFIES (86), GOLDARNS (80), EUSTATIC (80) on seed 20264442. These are replay observations, not claims that MCCFR caused each miss.

## Reproducibility

The tree was dirty at run time; panel JSON records git revision `24f491e` and does not contain the uncommitted EX-241 implementation. No commit was created. Seeds and treatment/control arms were registered in `docs/plan/benchmark-seeds.md` before the preregistration. Full pytest passed after the feature and telemetry correction: **450 passed, 1 skipped**. Release native build, focused MCCFR Rust tests (3 passed), and hidden-rack-focused pytest (3 passed) passed.

Panel commands (run from `mitsake/`; the five substitutions below are the complete invocations):

```text
SCRABBLE_ENGINE=rust
MACONDO_CGP_BOT_TIMEOUT_SIM=1200
PYTHONUNBUFFERED=1
python scripts/ex043_macondo_panel.py --experiment-id EX-241 --macondo-opponent macondo-simming --base-seed 20264416 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-mccfr-rack-response --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_screen_20264416_5games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-241 --macondo-opponent macondo-simming --base-seed 20264421 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_control_screen_20264421_5games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-241 --macondo-opponent macondo-simming --base-seed 20264426 --games 10 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-mccfr-rack-response --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_confirm_20264426_10games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-241 --macondo-opponent macondo-simming --base-seed 20264436 --games 10 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_control_confirm_20264436_10games.json --overwrite
python scripts/ex043_macondo_panel.py --experiment-id EX-241 --macondo-opponent macondo-hasty-cgp --base-seed 20264446 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-mccfr-rack-response --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_guardrail_20264446_5games.json --overwrite
```

Timeline replay commands (run from `mitsake/`):

```text
SCRABBLE_ENGINE=rust MACONDO_CGP_BOT_TIMEOUT_SIM=1200 PYTHONUNBUFFERED=1 python scripts/game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_screen_20264416_5games.json --timeline-id EX-241-treatment-screen --max-games 5 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --search-depth2-mccfr-rack-response --overwrite
SCRABBLE_ENGINE=rust MACONDO_CGP_BOT_TIMEOUT_SIM=1200 PYTHONUNBUFFERED=1 python scripts/game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_control_screen_20264421_5games.json --timeline-id EX-241-control-screen --max-games 5 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --overwrite
SCRABBLE_ENGINE=rust MACONDO_CGP_BOT_TIMEOUT_SIM=1200 PYTHONUNBUFFERED=1 python scripts/game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_confirm_20264426_10games.json --timeline-id EX-241-treatment-confirm --max-games 10 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --search-depth2-mccfr-rack-response --overwrite
SCRABBLE_ENGINE=rust MACONDO_CGP_BOT_TIMEOUT_SIM=1200 PYTHONUNBUFFERED=1 python scripts/game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_control_confirm_20264436_10games.json --timeline-id EX-241-control-confirm --max-games 10 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --overwrite
SCRABBLE_ENGINE=rust MACONDO_CGP_BOT_TIMEOUT_SIM=1200 PYTHONUNBUFFERED=1 python scripts/game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-241_treatment_guardrail_20264446_5games.json --timeline-id EX-241-treatment-guardrail --max-games 5 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --search-depth2-mccfr-rack-response --overwrite
```

All five raw panel JSON files are in `bench-external/`.

## Next

Do not promote or retune CFR iteration count, rack abstraction, or root strategy sampling from these results. Survey and preregister a different mechanism under the exploration policy with fresh seeds beginning at `20264451`; preserve the frozen EX-182 promotion court.
