# M511 result: eight-world response selector screen

**Disposition: complete; preregistered positive-mean continuation rule failed. Do not run the 20-game confirmation on this treatment as-is.** The paired point estimate favored the score-only control on every seed, but uncertainty remains wide. This is exploratory evidence, not a promotion or rung decision.

## Integrity

- All five common fresh seeds (20269583-20269587) completed in both arms: 10/10 legal terminal games, zero truncations, helper failures, or Mitsake decision-deadline overruns.
- Both arms used Rust EX-182 settings, the same 1,200ms total Mitsake decision deadline, same Macondo v0.13.9 `SIMMING_BOT` helper/data, same 3,000ms Macondo decision context, and one simming thread.
- Control used `score`; treatment used `counter_search_expected`. No other search option differed.
- Combined wall time was 456.4 seconds (control 213.2s; treatment 243.1s), below the 7,200-second cap.

## Preregistered outcome

Primary is treatment-minus-control spread on the five shared seeds:

| Seed | Control | Treatment | Difference |
|---:|---:|---:|---:|
| 20269583 | +159 | +146 | -13 |
| 20269584 | +3 | -22 | -25 |
| 20269585 | +62 | -150 | -212 |
| 20269586 | +169 | +163 | -6 |
| 20269587 | -5 | -28 | -23 |

Paired mean difference: **-55.8 points**; t 95% CI (df=4): **-164.6 to +53.0**. Five of five paired differences were negative. The preregistered rule required a positive paired mean to proceed to a 20-game exploration confirmation, so that confirmation is not authorized by this screen.

Arm summaries were control **+77.6** (95% CI **-25.6 to +180.8**, 4-0-1 W-D-L) and treatment **+21.8** (95% CI **-141.6 to +185.2**, 2-0-3). These five-game intervals are descriptive and do not establish advantage over Macondo.

## Compute diagnosis

Both arms used essentially the same wall time per Mitsake decision: median 923ms control and 928ms treatment. The treatment completed 1,433 full depth-2 trials versus 6,123 control trials, with 58 versus 28 depth-2 cap hits. Search-decision medians were 923ms and 928ms; Macondo medians were 3,106ms and 3,104ms. Thus, the treatment respected the fixed clock but used about **4.3× fewer full depth-2 trials** across this small cohort. That is a plausible cost mechanism for the negative screen result, not a demonstrated causal explanation.

M508 showed good top-reply agreement for eight worlds on a small public-state cohort. M511 shows that per-decision estimator cost matters under the full search clock: a locally accurate reply selector can still lower practical strength if it sharply reduces the number of root trials. Next investigate a cheaper/adaptive world allocation on fresh public states before another match screen. Do not rerun M511 unchanged.

## Reproduction and artifacts

Analysis: `M-511_paired_analysis.json`; reproduce from `mitsake/` with `python scripts/m511_analyze.py`. Raw panels and turns: `M-511_control.json`, `M-511_control.jsonl`, `M-511_treatment.json`, `M-511_treatment.jsonl`. Supervisor and frozen inputs: `M-511_supervisor.json`, `M-511_implementation_freeze.json`, `M-511_information_set_response_screen_preregistration.md`. Implementation defaults, official court, and champion remain unchanged.
