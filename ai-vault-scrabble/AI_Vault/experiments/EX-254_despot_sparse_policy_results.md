# EX-254 results — DESPOT-lite sparse scenario policy

**Status:** treatment and matched-control screens complete; preregistered exploration confirms authorized by the screen and fidelity gates. No rung promotion.
**Preregistration:** [EX-254](EX-254_despot_sparse_policy_preregistration.md), amended only to replace the treatment block consumed by a pre-result telemetry error.
**Survey:** [M-269](M-269_despot_sparse_policy_survey.md).

## Court, implementation, and code state

Treatment and control used Rust, NWL23, macondo-simming, depth 2, 12 candidates, 64 requested scenarios, equity_score_union, 6,000 ms/decision, exact-endgame threshold 6, max-score replies, legacy transition/utility, uniform racks, flat clock, and the score-sacrifice guard. Treatment used search_depth2_objective=despot; control used spread.

The panel was run on a dirty worktree at HEAD 24f491e0f00b1419b2217c6eb2da1fdd974bd466; the experimental implementation is not represented by that commit. Both panels completed all five games. No pytest run overlapped a panel. The pre-change full suite passed 469 tests, 1 skipped; the post-change full suite passed 469 tests, 1 skipped. Rust release tests passed 38/38, and maturin develop --release succeeded.

## Screen results

| Arm | Seeds | Mean spread | 95% CI | Score rate | Cap hits | Full / fallback trials | Panel wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| DESPOT treatment | 20264971–20264975 | +6.8 | −59.3 to +72.9 | 0.40 (2–3) | 28/60 (0.4667) | 33,664 / 28 | 1,006.8 s |
| Spread control | 20264941–20264945 | +18.4 | −48.1 to +84.9 | 0.40 (2–3) | 34/60 (0.5667) | 47,873 / 17,023 | 828.2 s |

Treatment minus control was −11.6 spread (approximate independent-arm 95% CI −105.4 to +82.2). These five-game screens are discovery evidence only. Neither arm clears rung 13.

The treatment screen passed its preregistered continuation conditions: mean spread exceeded −40, score rate exceeded .15, and the fidelity threshold passed. It therefore advances to the registered 10-game treatment and 10-game control exploration confirms. The treatment’s selected policy was active on only 27/59 replayed search decisions; the other decisions fell back at the cap. This limits how much of the screen reflects the intended continuation policy and will be reported with the confirm.

## Treatment mechanism fidelity and replay

The mirrored treatment timeline contains 119 plies and 59 search decisions. Its echo confirms 6,000 ms, 64 scenarios, and despot objective. **57/59 decisions (96.6%)** built at least two observation branches while at least two candidates each received 16 or more complete scenario values. Aggregate treatment replay telemetry: 3,606 completed scenarios, 53,471 candidate observation branches, 8,707 merged scenario assignments, 1,257 selected-policy branches, and 2,514 points of selected branch penalty. Thirty of 59 replayed decisions hit the 6,000 ms cap.

The screen JSON itself reports cap hits on 28/60 decisions. Replay and live panels differ because both seats are wall-clock nondeterministic; final spreads diverged on 4/5 treatment games and 4/5 control games. Timeline files are diagnostic replays, not replacements for live panel outcomes.

Three patterns from the treatment/control traces:

1. Opponent high-score bingos remained frequent. Treatment replays included YAHRZEIT for 96 and FRONTAGE for 89 on seed 20264973; that replay ended +4, matching the live panel result.
2. Treatment seed 20264972 saw CARAFES for 108 with only four tiles in the bag and replayed −97 versus live −28, showing substantial late-game replay divergence.
3. Treatment seed 20264971 saw STOtINKI for 84 and ENTOILED for 59; its replay ended −19 versus live −12. Control traces also contained large plays, including EUPHOrIA for 89 on seed 20264941, whose replay spread diverged from live −2 to +207.

## Confirm results

| Arm | Seeds | Mean spread | 95% CI | Score rate | Cap hits | Full / fallback trials | Panel wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| DESPOT treatment | 20264946–20264955 | +4.0 | −77.5 to +85.5 | 0.60 (6–4) | 68/118 (0.5763) | 120,117 / 68 | 2,287.3 s |
| Spread control | 20264956–20264965 | −41.6 | −104.9 to +21.7 | 0.40 (4–6) | 75/116 (0.6466) | 97,841 / 36,303 | 3,264.4 s |

Treatment minus control is **+45.6 spread**, with an approximate independent-arm Welch 95% CI of **−64.9 to +156.1** (SE 52.6, df 17.0). This is inconclusive and does not meet the formal promotion rule. Both panels ran under the same 6,000 ms requested cap, although observed mean runtime and fallback usage differed. The combined confirm wall time was 5,551.7 seconds (92.5 minutes), below the four-hour exploration cap.

The treatment met its registered mechanism-fidelity gate in the live panel: 114/116 decisions built at least two observation branches and gave at least two candidates 16 or more complete scenario values. The treatment selected policy on 116 decisions; cap hits were 68/118. Across the panel, it evaluated 6,958 complete scenarios, created 104,337 observation branches, merged 15,780 scenario assignments, selected 2,250 continuation branches, and applied 4,500 branch-penalty points. The control had 75/116 cap hits and 36,303 depth-1 fallback trials, versus 68 fallback trials for treatment.

The five-game hasty guardrail was +28.6 (95% CI −61.9 to +119.1), score rate 0.60 (3–2), with 38/60 cap hits and 55,788 full / 38 fallback trials. It showed no collapse but is diagnostic only.

## Mirrored timelines and forensics

All confirm and guardrail games were replayed with their registered court settings. Treatment confirm: 232 turns, 112 search decisions; 109/112 replay decisions met the branch/candidate fidelity criterion, and 68 hit the cap. Replay telemetry totals were 6,599 scenarios, 97,860 branches, 13,096 merged assignments, 2,059 selected continuation branches, and 4,118 penalty points. Control confirm: 226 turns, 109 search decisions, 69 replay cap hits. Guardrail: 120 turns, 58 search decisions; 55/58 met the criterion, 40 hit the cap, and 3,278 scenarios produced 51,969 branches and 5,230 merges.

The replays diverged from live panel spreads on most games, consistent with both seats' wall-clock nondeterminism. For example, treatment seed 20264949 replayed −226 versus live −226 (match), while seed 20264948 replayed −157 versus live +140. Control seed 20264956 replayed +125 versus live +1; seed 20264957 matched at −124. Use replay moves for diagnostics, not as strength outcomes.

Move-level examples show that a high-scoring play alone did not prevent a loss: the treatment replay played OvEREASY for 149 on seed 20264948 and ended −157; it also played ReLAXES for 115 on seed 20264950 and ended −225. The control replay included LIXIvIA for 97 on seed 20264963 and ended −122. The hasty guardrail replay played BRAKEMEN for 94 on seed 20264968 and ended −65. Treatment's design also remained cap-sensitive: the DESPOT-selected policy was active on 111/112 replay decisions, but 68 decisions still reached the cap. These are examples, not causal attributions; live/replay trajectory differences limit the inference.

## Artifacts and disposition

- Treatment panel JSON: bench-external/EX-254_treatment_screen_20264971_5games.json
- Control panel JSON: bench-external/EX-254_control_screen_20264941_5games.json
- Correct-court treatment timeline: traces/EX-254-treatment-screen-timeline.jsonl
- Correct-court control timeline: traces/EX-254-control-screen-timeline.jsonl
- Treatment confirm timeline: traces/EX-254-treatment-confirm-timeline.jsonl
- Control confirm timeline: traces/EX-254-control-confirm-timeline.jsonl
- Hasty guardrail panel and timeline: bench-external/EX-254_hasty_guardrail_20264966_5games.json and traces/EX-254-hasty-guardrail-timeline.jsonl
- The earlier incorrect-default-court and pre-telemetry traces are retained with wrong-court or court-mirror names and excluded from fidelity analysis.
- The original treatment block 20264936–20264940 is consumed by an implementation abort with no result; replacement treatment block 20264971–20264975 is registered and used.

**Disposition:** ambiguous exploration confirm. EX-254 does not clear rung 13 and does not change champion defaults. Keep the DESPOT path opt-in. The next package must change mechanism; do not retune the fixed branch penalty or scenario count based on these seeds. Rung 13 promotion remains frozen to the EX-182 court.
