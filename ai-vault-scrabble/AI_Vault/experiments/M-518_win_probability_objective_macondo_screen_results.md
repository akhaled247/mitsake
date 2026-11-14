# M518 result: estimated win-probability objective screen

**Disposition: valid screen, continuation rule failed.** All games were valid and within the frozen budget, but win-probability treatment did not produce a positive paired spread mean. Do not run the registered 20-pair confirmation on this unchanged objective.

## Integrity

- Five registered common seeds (20269638-20269642), ten terminal games, no truncation/helper failure or decision-deadline overrun; combined wall time 416.19s of 7,200s.
- All 41 frozen source/config/helper hashes and all 20 Macondo data hashes matched.
- EX-182 settings, opponent, seat assignment, lexicon and 1,200ms Mitsake / 3,000ms Macondo budgets matched across arms. The focused Rust objective wiring test passed before the freeze.

## Preregistered screen

- Treatment-minus-control spread differences: **[-70, -79, +154, -85, +64]**.
- Paired mean: **-3.2 points**; two-sided paired t 95% CI (df=4): **-136.5 to +130.1**; 2 positive / 3 negative / 0 ties. The registered continuation rule required positive mean, so it failed.
- Control mean spread **+24.4**, 3-0-2 W-D-L. Treatment mean spread **+21.2**, 2-0-3.
- Full depth-2 trials: **6,114 control vs 6,622 treatment**. Median search latency was 793.5ms vs 603.5ms; maxima 1,108.1ms vs 988.6ms. Both arms had zero deadline overruns.

The five-pair interval is wide and does not establish harm or equivalence. The treatment's extra trial throughput did not yield positive spread evidence in this cohort. Do not pool with M517 or tune the Gaussian margin model on these seeds.

## Decision and next investigation

Close the unchanged parametric `win_prob` objective as a strength candidate. Preserve it as opt-in research code; no champion, default, official rung or EX-182 change.

The direct win-probability objective has not shown an advantage here, while it ran more trials at lower median latency. A distinct next hypothesis is to replace the fixed Gaussian approximation with direct empirical win/loss outcomes from full-game rollouts. Before a competitive panel, verify that empirical win-rate estimates are reliable at the available trial budget and do not sacrifice paired spread excessively. Register that mechanism on new seeds; do not reuse M518.

## Artifacts

- Preregistration/freeze: `M-518_win_probability_objective_macondo_screen_preregistration.md`, `M-518_implementation_freeze.json`.
- Runner/analyzer: `mitsake/scripts/m518_win_probability_macondo_screen.py`, `mitsake/scripts/m518_analyze.py`.
- Panels, traces, logs, supervisor, paired analysis and integrity audit are retained alongside this report.
