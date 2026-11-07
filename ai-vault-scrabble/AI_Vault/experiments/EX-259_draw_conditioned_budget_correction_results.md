# EX-259 results — budget-corrected draw-conditioned rack filter

**Status:** exploration confirm ambiguous relative to its matched control; rung 13 remains blocked. No promotion.  
**Preregistration:** [EX-259 preregistration](EX-259_draw_conditioned_budget_correction_preregistration.md).  
**Panel revision:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this hash does not include the EX-259 changes.  
**Code gate:** focused tests passed 26/26; full pytest passed 481 passed, 1 skipped after the Python budget correction. No Rust files changed for EX-259.

## Registered treatment and control screens

| Arm | Seeds | Wins–losses | Mean spread | 95% CI | Score rate | Wall time |
|---|---|---:|---:|---:|---:|---:|
| Draw-conditioned treatment | `20265156–20265160` | 3–2 | +51.2 | −60.3 to +162.7 | .60 | 1,392.9s |
| Uniform-rack control | `20265161–20265165` | 1–4 | +6.8 | −83.1 to +96.7 | .20 | 669.2s |

The treatment passed its registered fidelity gate at 48/50 eligible full updates (96.0%) and was not crushed, so the matched control and 20-game exploration confirms proceeded. The screen difference was +44.4 points (approximate Welch 95% CI −98.8 to +187.6).

## Twenty-game exploration confirms

| Arm | Seeds | Wins–losses | Mean spread | 95% CI | Score rate | Wall time |
|---|---|---:|---:|---:|---:|---:|
| Draw-conditioned treatment | `20265166–20265185` | 6–14 | −12.5 | −50.18 to +25.18 | .30 | 6,712.8s |
| Uniform-rack control | `20265186–20265205` | 2–18 | −68.0 | −106.88 to −29.12 | .10 | 5,890.6s |

Treatment minus control was **+55.5 spread**, approximate independent-arm Welch 95% CI **−0.4 to +111.4** (SE 27.62, df 38.0). The treatment arm itself is ambiguous and below zero; the relative interval also crosses zero. This is exploration evidence only, not a rung clear. The confirm pair stayed within its registered combined four-hour wall cap.

## Compute and posterior diagnostics

| Diagnostic | Treatment | Matched control |
|---|---:|---:|
| Search decisions | 238 | 232 |
| Mean Mitsake search compute per decision | 7,055.7ms | 7,244.3ms |
| Depth-2 cap-hit fraction | .7185 | .7026 |
| Effective cap, median / p90 | 4,145ms / 6,000ms | 6,000ms / 6,000ms |
| Posterior inference time | 430.87s total; 2.03s/update | none |
| Draw-conditioned updates | 212; 198/212 full (93.4%) | none |
| ESS | 21,755 total; 102.6/update | none |
| Exact endgame | 0 solves | 6 solves; 887 nodes |

The corrected budget accounting reduced rollout time by measured posterior inference, but average measured search compute remained above the configured 6,000ms in both arms. The treatment used about 2.6% less mean compute than the control, while both showed timing overshoot. Panel JSON does not expose opponent CPU or per-move compute; no opponent timeouts or truncated games were recorded. The results therefore report Mitsake compute and total panel wall time, and mark opponent compute as unavailable in this harness artifact.

Treatment full-update fidelity improved from EX-258's 85.7% to 93.4%, above the 90% gate. The posterior had a mean ESS of about 103/128 across updates. Its inference overhead lowered the median rollout cap to 4.15 seconds, and 71.9% of decisions still hit the effective cap.

## Hasty-cgp guardrail

The registered diagnostic on `20265206–20265210` completed 4–1: mean spread **+55.2** (95% CI **−20.19 to +130.59**), score rate .80, wall time 441.9s. Mean Mitsake compute was 7,174.3ms/decision; depth-2 cap-hit fraction was .6393. There were 55 draw-conditioned updates, of which 51 completed fully (92.7%), with 109.66s total posterior time. This is a non-collapse diagnostic only.

## Same-seed replay and loss patterns

All 45 completed panel games were replayed with matching seeds and court settings. Replay outcomes diverged from live outcomes under wall-clock nondeterminism: exact spread agreement was 0/20 treatment, 2/20 control, and 1/5 guardrail games; mean absolute divergence was 92.0, 63.4, and 76.0 points respectively. Panel JSON remains authoritative.

1. Treatment seed `20265170` lost 93 points live and 167 on replay; replay opponents scored 98 (`DAMpEST`), 80 (`INDICAN`), and 64 (`TOUGhEN`).
2. Treatment seed `20265182` was −152 live but +46 on replay. The replay opponent scored 104 (`QUINTiLE`), 97 (`INDIGOS`), and 89 (`FOREDATE`), illustrating how replay divergence can reverse game outcomes.
3. Treatment seed `20265171` lost 164 live and 109 on replay; the replay included 125 (`ReALIZE`) and 83 (`FeRNINST`) early high-scoring plays.
4. Control seed `20265201` lost 314 live and 258 on replay; the opponent scored 89 (`bORIDES`), 84 (`SPONDEE`), and 74 (`TrOUTIER`). Control seed `20265191` lost 203 live and 192 on replay, including 109 (`ZOARIaL`) and two 70-point replies.
5. The guardrail was mixed despite its positive mean: seed `20265208` replayed at −149 versus +117 live, with 88 (`SOLACED`) and 75 (`WATERED`) late; seed `20265209` matched at +125.

These traces show repeated high-scoring opponent plays in both confirm arms. They do not establish a reliable bingo-defense gain, and the high replay divergence limits move-level attribution.

## Artifacts and commands

- Screens: `bench-external/EX-259_treatment_scrun_20265156_5games.json`, `EX-259_control_scrun_20265161_5games.json`.
- Confirms: `bench-external/EX-259_treatment_confirm_20265166_20games.json`, `EX-259_control_confirm_20265186_20games.json`.
- Guardrail: `bench-external/EX-259_guardrail_20265206_5games.json`.
- Timelines: `traces/EX-259-treatment-seed-block.jsonl` (133 turns), `EX-259-control-seed-block.jsonl` (113 turns), `EX-259-treatment-confirm.jsonl` (474 turns), `EX-259-control-confirm.jsonl` (489 turns), and `EX-259-guardrail.jsonl` (117 turns).
- Strength-panel treatment command used `--search-opponent-rack-model draw_conditioned_observed_play`; control used `uniform`. Both used Rust depth 2, 6,000ms, 12 candidates, 64 trials, `equity_score_union`, exact threshold 6, and `macondo-simming`; the guardrail used the treatment model against `macondo-hasty-cgp`.
- Timeline replay used `scripts/game_timeline_replay.py --max-games 20|5 --rollout-depth 2 --trials 64 --candidates 12 --ms-cap 6000 --exact-endgame-tile-threshold 6 --opponent-rack-model draw_conditioned_observed_play|uniform --overwrite` with each matching panel JSON.

All strength panels ran serially with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. No tests overlapped a panel.

## Decision

The corrected draw-conditioned filter met its particle-completion gate and improved strongly over the uniform control by point estimate, but its 20-game relative interval still crosses zero and the treatment mean remains negative. Do not promote or change the champion default. Keep this mechanism as a discovery candidate, and continue to a newly surveyed, preregistered integrated mechanism on fresh seeds beginning at `20265211`. Any rung clear still requires a separate, locked confirm on the frozen EX-182 promotion court: mean spread at least +8 and 95% CI lower bound above zero.
