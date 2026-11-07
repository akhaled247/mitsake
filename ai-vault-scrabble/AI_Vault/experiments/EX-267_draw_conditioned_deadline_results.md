# EX-267 results - draw-conditioned racks under a decision deadline

**Disposition:** treatment screen **crushed**; no exploration confirms or guardrail ran. The treatment also failed the compute-matching gate: measured search work exceeded 6,000ms/decision on average, and same-seed replay showed frequent deadline overruns. Rung 13 remains blocked on the frozen EX-182 promotion court.

## Screens

Both screens used Rust against NWL23 `macondo-simming`, depth 2, 12 candidates, 64 configured trials, `equity_score_union`, 6,000ms configured decision deadline, spread objective, max-score replies, legacy transitions/utilities, uniform allocation, exact endgame threshold 6, and the score-sacrifice guard. The treatment enabled the frozen 128-particle `draw_conditioned_observed_play` model. The control used uniform racks. The tree was dirty at `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; that revision does not contain the working-tree changes.

| Arm | Seeds | Games | Mean spread | 95% CI | Score rate | Wall time | Cap-hit | Mean measured search | Other measured compute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Treatment | 20265621-25 | 5 | -62.0 | -211.89 to +87.89 | .20 (1-4) | 1,218.4s | .8167 (49/60 decisions) | 7,599.6ms/decision | 111.16s posterior sampling |
| Control | 20265626-30 | 5 | -34.6 | -143.84 to +74.64 | .60 (3-2) | 3,311.4s | .6441 (38/59 decisions) | 6,877.0ms/decision | none |

The independent-arm treatment-minus-control screen estimate is **-27.4**, with an approximate normal 95% interval **-212.6 to +157.8**. The treatment meets the preregistered crushed rule (mean <= -40), so no confirm or guardrail was eligible. The treatment completed 51/52 full particle updates (98.08%), passing its fidelity gate; it also recorded eight expected model fallbacks. Treatment measured 455.98s of search plus 111.16s of posterior sampling, or about 9.45s per each of 60 search decisions. Control measured 405.74s of search, or 6.88s per each of 59 decisions. Therefore the arms did not match realized compute and neither respected the intended 6,000ms cap on average.

## Deadline and replay audit

The panel-level aggregator omitted the decision-overrun counters even though the agent and per-turn replay diagnostics record them. The live panel's `mean_search_ms_per_decision` alone exceeded 6,000ms in both arms. Same-seed replays recorded more than 100ms overrun on 42/57 treatment search decisions and 38/63 control decisions; the maximum observed overruns were 8,658ms and 9,096ms respectively. These replay counts are diagnostic, not live-panel counts. The hard-deadline gate is failed; do not promote this wrapper or use these panels as a matched-compute comparison.

All ten completed games were replayed serially:

| Seed | Treatment live | Treatment replay | Control live | Control replay |
|---:|---:|---:|---:|---:|
| 20265621 / 20265626 | -250 | -250 | +44 | +11 |
| 20265622 / 20265627 | -149 | -163 | -101 | -124 |
| 20265623 / 20265628 | -21 | -60 | +94 | +71 |
| 20265624 / 20265629 | -95 | -110 | -217 | -36 |
| 20265625 / 20265630 | +205 | +1 | +7 | -10 |

Treatment live/replay final-spread MAE was 54.4 points/game; control MAE was 55.4. The substantial replay divergence means replay timing is evidence of a defective deadline implementation, not a substitute for missing live-panel overrun counters. Trace files contain 115 treatment turns and 127 control turns.

## Decision and reservations

EX-267 is a crushed treatment screen and a deadline-correctness failure. No treatment/control confirms or hasty guardrail ran. Retire conditional seeds `20265631-20265675` unused; they cannot be reassigned. The screen blocks `20265621-20265630` are consumed. Next fresh seed is `20265676`. Fix and revalidate cooperative move-generation deadlines and panel overrun aggregation before a new budgeted panel.

## Artifacts

- [Treatment panel JSON](bench-external/EX-267_treatment-screen_20265621_5games.json)
- [Control panel JSON](bench-external/EX-267_control-screen_20265626_5games.json)
- [Treatment replay](traces/EX-267_treatment-screen_20265621.jsonl)
- [Control replay](traces/EX-267_control-screen_20265626.jsonl)
- [Preregistration](EX-267_draw_conditioned_deadline_preregistration.md)

Both panels and replays ran serially; no pytest overlapped a Macondo run. Exploration evidence does not change the EX-182 promotion court or clear rung 13.
