# M-371: paired-action confidence-sequence synthetic audit

## Hypothesis

For bounded potential action returns evaluated on the same independently sampled worlds, confidence sequences on paired action differences can eliminate clearly inferior actions while controlling familywise false elimination, and positive shared-world covariance can reduce simple regret or sampling cost versus independent-arm intervals. This is a mechanism calibration study only; it is not a Scrabble strength claim.

## Mechanism and source

For each unordered pair, transform the paired return difference from `[-1,1]` into `[0,1]`. Maintain a two-sided time-uniform empirical-Bernstein confidence sequence with the running sample mean as a predictable forecast. Allocate the familywise error budget by Bonferroni across all unordered pairs. Eliminate an active action only when the lower bound on the empirical leader's paired mean advantage over it is strictly positive. A leader may change; all pair sequences are maintained from the shared worlds.

The interval construction follows Theorem 4 and the polynomial stitched sub-exponential boundary in Howard, Ramdas, McAuliffe & Sekhon, *Time-Uniform, Nonparametric, Nonasymptotic Confidence Sequences*, Annals of Statistics 49(2), 2021, DOI https://doi.org/10.1214/20-AOS1991, author preprint https://arxiv.org/abs/1810.08240. Theorem 4 allows bounded observations and predictable forecasts; its two-sided coverage is at least `1-2 alpha`. The stitched boundary uses `eta=2`, `m=1`, `h(k)=(k+1)^1.4 zeta(1.4)`, and sub-exponential scale equal to the observation range. Pairwise alpha is `0.05/(2 * choose(K,2))`, so a union bound gives at most 0.05 familywise miscoverage across all pairs and all times. No copied code.

## Frozen simulation

- Script: `mitsake/scripts/m371_paired_cs_audit.py`; output: `experiments/M-371_paired_cs_audit.json`.
- RNG seed `3710001`; 1,000 replicates per cell; eight arms; up to 1,024 shared worlds per replicate; maximum accounting is 8,192 arm evaluations per replicate.
- Bounded potential returns have known means: unique best at 0.5 and seven equal alternatives at `0.5-gap`; best-vs-each-alternative gaps are `{0, .02, .06}`. Each arm receives centered common Rademacher noise and independent centered Rademacher noise with total amplitude at most 0.12; common fraction of noise variance is `{0, .5, .9}`. Thus returns stay in `[0,1]`, means are exact, and all action returns for a world are jointly observed.
- Primary: any false elimination of the unique true best (ties count all arms as optimal), with Wilson 95% interval. Secondary: simple regret, selected-best rate, mean/median worlds to stopping, by gap and covariance condition.
- Mechanism check: false-elimination rate should remain compatible with the 5% familywise target under all nine frozen cells. If its Wilson lower bound exceeds 5% in any cell, reject the implementation/model calibration. Width and stopping behavior are reported even if the rule is valid but ineffective.
- Limit: this is not held-out validation against alternative return distributions, negative correlation, without-replacement tile worlds, adaptive world generation, or Macondo/Mitsake rollouts. No production or Scrabble experiment is authorized by this audit.

## Reproduction

From `mitsake/`: `python scripts/m371_paired_cs_audit.py`. No Scrabble seed ledger entries are used.

## Pre-result correction log

Before obtaining aggregate outcomes, a one-trial smoke check found that the initial script divided each configured gap by seven. That made the actual best-to-alternative gap .0086 for the nominal .06 cell. The implementation and this frozen specification were corrected to use the registered gap directly. The smoke check was not included in the audit; the interrupted initial batch wrote no artifact. The corrected batch uses the same seeds, replicate counts, distributions, error allocation, stopping rule, and output metrics.
