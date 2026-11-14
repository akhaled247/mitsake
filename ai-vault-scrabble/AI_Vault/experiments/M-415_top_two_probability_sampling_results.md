# M-415 Top-Two Probability results

## Preregistered outcome

M-310 passed all ten fresh Macondo v0.13.8 `macondo-simming` games on seeds 20267155?20267164: 243 trace rows, 121 valid search turns and unseen-multiset checks, zero exclusions and privacy violations. The panel had no truncated games. Match outcomes were excluded from root selection and move evaluation. The 30-root selector produced ten roots in each frozen phase, with 12 legal candidates per root.

All five methods used exactly 96 native depth-two evaluations/root. Each selected move was scored on 128 independent holdout worlds with full 12-value vectors retained. All 30 roots finished below the 240-second cap (min 28.74s, max 190.71s); summed root runtime 1399.22s was below the 1,800-second cap.

Primary: Top-Two Probability minus paired-sequential mean holdout regret was **+0.350 points**, game-cluster bootstrap 95% **[-1.579, +2.153]**. Positive favors paired sequential. The preregistered improvement gate (mean <= -1 and upper endpoint <0) failed; the interval includes both a meaningful TTP improvement and harm, so the strength of the mechanism effect remains uncertain.

## Holdout regret by method

| Method | Overall mean | Early | Middle | Late | Oracle matches |
|---|---:|---:|---:|---:|---:|
| independent_uniform | 3.772 | 4.219 | 2.487 | 4.609 | 12/30 |
| kg_common_start | 3.221 | 2.790 | 4.049 | 2.824 | 13/30 |
| paired_sequential | 3.103 | 2.610 | 5.058 | 1.640 | 16/30 |
| paired_uniform | 3.198 | 2.420 | 2.100 | 5.075 | 14/30 |
| top_two_probability | 3.453 | 1.784 | 4.300 | 4.276 | 14/30 |

TTP and paired sequential chose different moves on 18/30 roots (six per phase); these counts are descriptive. TTP had its lowest phase regret early and higher regret in middle/late phases, but phase-specific gates were not preregistered.

## Interpretation and disposition

Top-Two Probability did not improve on paired sequential under the registered signal rule. The point estimate was slightly adverse, while its interval is broad. Do not tune posterior draws, variance floors, or phase boundaries using these roots. The result does not falsify all posterior allocation: the flat-normal, pooled-variance belief remains a strong modeling assumption, and top-two selection used a finite 2,048-draw approximation.

This is fresh-position move-identification evidence only. No competitive-strength inference or promotion is supported. Champion, production defaults, M-380/M-407 no-go findings, and EX-182 gates remain unchanged.

## Reproduction and artifacts

Run the panel, M-310 audit, then the frozen analysis command in the preregistration. Full per-world value vectors, TTP posterior probabilities/query logs, and root results are in the JSON. The progress journal records the root roster before evaluation.

- Preregistration: `M-415_top_two_probability_sampling_preregistration.md`
- Source/input freeze: `M-415_implementation_freeze.json`
- Completed results/progress: `M-415_top_two_probability_sampling_results.json` and `.progress.jsonl`
- Analysis freeze: `M-415_analysis_freeze.json`
- Panel, trace, M310 audit, runner, and hashes: `M-415_analysis_manifest.json`

No benchmark threshold or promotion gate changed.
