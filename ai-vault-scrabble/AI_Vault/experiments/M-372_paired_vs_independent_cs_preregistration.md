# M-372: paired vs independent confidence-sequence comparison

## Hypothesis

At equal maximum arm-evaluation budget, paired-difference empirical-Bernstein confidence sequences stop sooner and retain no worse simple regret than independent-arm confidence sequences when actions share same-sign world noise. When the common factor loads with opposite signs across actions, the paired advantage should shrink or reverse. Fixed uniform sampling is the budget-matched non-elimination baseline.

## Design

- Held-out bounded potential-outcome generator with 8 actions, best mean 0.5 and seven alternatives at `0.5-gap`, gaps `{0.02, 0.06}`.
- Rademacher common factor and independent per-action factors; total noise amplitude 0.12, common-noise variance fraction `{0.5, 0.9}`. Two preregistered loading patterns: all actions load with the same sign (shared noise cancels in differences), and half load with the opposite sign (best arm index 0 is in the positive group; competitors split evenly). Marginal bounds stay in `[0,1]` and means are exact.
- 500 replicates per cell, seed `3720001`, up to 1,024 worlds / 8,192 action evaluations.
- **Paired CS:** M-371 pair differences, shared worlds, two-sided anytime empirical-Bernstein intervals, alpha `0.05/(2 * choose(8,2))`.
- **Independent CS:** each action has independent observations; per-arm two-sided anytime empirical-Bernstein CS with alpha `0.05/(2*8)`. Eliminate only when the empirical leader's LCB exceeds an active rival's UCB.
- **Uniform:** evaluate all eight actions for 1,024 draws and select the largest empirical mean.
- Each method has an independent stream within a replicate; all use the same maximum of 8,192 action evaluations. Record familywise elimination of the true best, simple regret, best-selection rate, and total action evaluations. Report paired-vs-independent replicate-level regret differences with percentile bootstrap 95% intervals (10,000 resamples, seed `3720002`).

## Decision rules and limits

- A familywise false-elimination Wilson lower endpoint above 5% in any paired-CS cell falsifies transfer of M-371's calibration to this held-out correlation structure. This is about the algorithmic guarantee under the generator, not strength.
- A useful paired-sampling signal requires fewer mean evaluations than independent CS in the same-sign cells, with no worse simple regret; report mixed-sign harm if present. If regret CIs overlap zero, call the comparison inconclusive rather than infer superiority.
- This generator is not Scrabble: no tile depletion, opponent policy, board-dependent utility, adaptive draw distribution, or actual simulator. Even a clean win here only supports another simulator-calibration step.

## Reproduction

From `mitsake/`: `python scripts/m372_paired_vs_independent_cs.py`. No Scrabble seed ledger entries are used. No production/default or champion change follows from M-372.
