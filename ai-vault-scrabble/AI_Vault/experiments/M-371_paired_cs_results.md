# M-371 results — paired-action confidence-sequence synthetic audit

## Disposition

The frozen calibration **passed in the bounded synthetic model**: no false elimination of a true-best action occurred in 9,000 replicates. Every cell's Wilson 95% upper bound was 0.383%, below the preregistered 5% familywise threshold. This is a finite simulation check, not a proof of coverage and not validation for Scrabble rollouts.

The anytime paired CS was more willing to stop in the largest-gap cells when common noise was high: at best-vs-alternative gap 0.06, mean worlds to stop were 995.6 with zero common-noise variance, 871.3 at 50%, and 706.4 at 90%. At gap 0.02, no replicate stopped before the 1,024-world cap despite selecting the best action in all 3,000 runs. Tied-arm cases never stopped early, as expected.

## Frozen outcomes

| Best-to-alt gap | Common-noise variance fraction | False best eliminations / 1,000 | Wilson 95% interval | Mean regret | Best selected | Mean worlds |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.0 | 0 | [0.000%, 0.383%] | 0.000 | 10.0%* | 1,024.0 |
| 0.00 | 0.5 | 0 | [0.000%, 0.383%] | 0.000 | 13.8%* | 1,024.0 |
| 0.00 | 0.9 | 0 | [0.000%, 0.383%] | 0.000 | 12.1%* | 1,024.0 |
| 0.02 | 0.0 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 1,024.0 |
| 0.02 | 0.5 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 1,024.0 |
| 0.02 | 0.9 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 1,024.0 |
| 0.06 | 0.0 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 995.6 |
| 0.06 | 0.5 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 871.3 |
| 0.06 | 0.9 | 0 | [0.000%, 0.383%] | 0.000 | 100.0% | 706.4 |

*In ties, all eight actions are optimal; the reported rate is the fraction selecting arm 0 and is not a success rate.

Every cell used 1,000 replicates and at most 1,024 worlds. Each replicate's evaluation count was the number of active arms evaluated per world; maximum possible accounting was 8,192 evaluations. Seed `3710001`; total wall time `549.922` seconds.

## Interpretation and limits

- The observed zero false eliminations are consistent with the Theorem 4 stitched empirical-Bernstein CS plus Bonferroni allocation over 28 pairs. They do not prove coverage; the Wilson interval describes only Monte Carlo uncertainty under this generator.
- At zero gap, all actions are optimal and eliminating any action counts as a false elimination. The zero-event upper endpoint is below 0.4% in this finite simulation.
- More shared common noise lowers the variance of paired differences, and the clear-gap stopping cost moved in the predicted direction. The experiment did not include an independent-arm CS comparator, so it does not establish a relative advantage over that method.
- The fixed budget still selected the best in every non-tie replicate; the simple-regret result therefore gives no strength evidence. Small-gap stopping remained at the cap.
- No without-replacement tile draws, negative correlations, shifted or heavy-tailed return distributions, adaptive world sampling, actual Mitsake rollouts, Macondo, or strength matches were tested. The actual Scrabble transfer remains **untested**.

## Provenance and reproduction

- Preregistration: [M-371 preregistration](M-371_paired_cs_preregistration.md), including the pre-result parameter correction log.
- Artifact: [`M-371_paired_cs_audit.json`](M-371_paired_cs_audit.json).
- Script: `mitsake/scripts/m371_paired_cs_audit.py`; SHA-256 `b414ad9e30a085ec0f5188c5da03c9d0a59ba757cb90a5d26ff529c89ee7830d`.
- Run from `mitsake/`: `python scripts/m371_paired_cs_audit.py`.
- No Scrabble seed ledger entries were consumed. Champion, production defaults, EX-182, and sealed M-301 are unchanged.
