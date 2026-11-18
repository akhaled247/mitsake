# M636 preregistration: paired root-world sampling mechanism test

**Date:** 2026-11-14. **Primary family:** Compute allocation, sampling, and metareasoning (changes from Belief-state streak 2). **Class:** preregistered synthetic mechanism diagnostic. No Scrabble strength claim.

## Hypothesis

At a fixed total number of bounded evaluator observations, an eight-world shared-sample pilot can identify whether the current leader and runner-up benefit from common random numbers. Continuing paired worlds only when the pilot covariance is positive should lower best-action simple regret under positive shared effects while avoiding material harm when covariance is zero or adverse. The current native search evaluates root candidates in separate sequential loops; this experiment isolates whether pilot-adaptive coupling is useful before changing that architecture.

## Method

- Simulate 12 legal-action analogues with known means and one unique best action. Use mean gaps 0.25, 0.50, and 1.00 on a fixed 0-100 utility scale. Set `mu[0]=60`, `mu[1]=60-gap`, and `mu[a]=60-gap-2*(a-1)` for arms `a=2..11`. For every arm/world, return `Y[a]=mu[a]+12*s[a]*C+8*E[a]`, where `C` and each `E[a]` are independent equiprobable {-1,+1} variables. Positive regime has all `s[a]=+1`; zero regime has all `s[a]=0`; adverse regime has `s[0]=+1`, `s[1]=-1`, and `s[a]=+1` for `a>=2`. All values are in [0,100].
- Control draws 64 independent `(C,E[a])` worlds per arm. Treatment draws 8 shared pilot worlds for all 12 arms, chooses leader and runner-up by pilot mean with lowest-index tie break, computes their unbiased sample covariance, and uses paired shared worlds for the remaining 56 samples per arm iff that covariance is strictly positive; otherwise it uses independent worlds for the remaining samples. Pilot observations are included in each arm's final mean. Both arms therefore use exactly 768 observations per replicate and have identical per-arm marginals. Both choose the final arm by argmax of sample means with lowest-index tie break and use no early stopping. Use 100,000 Monte Carlo replicates per gap/regime, paired by replicate ID and fixed published PRNG seeds. Never use M624/M625 output rows as inputs.
- Primary: mean simple regret `true_best_mean - selected_arm_true_mean`, treatment minus control, by each of the nine gap/regime cells. Secondary: best-arm error rate, paired difference-return variance for the true best/runner-up pair, and Monte Carlo standard errors.

## Prediction and falsification

The directional hypothesis predicts the pilot selects shared sampling more often in the positive-covariance regime, and treatment lowers paired-difference variance and simple regret there. The practical mechanism gate passes only if treatment regret is at least 10% lower than control in at least two of the three positive-covariance gaps, with a paired 99% Monte Carlo interval below zero in each counted gap. Safety passes only if the paired 99% upper endpoint of regret increase is at most 0.05 utility points in every zero- and adverse-covariance gap. A 99% interval crossing zero is not evidence of improvement. This is a deliberately narrow synthetic gate, not a production acceptance criterion.

Falsify the proposed mechanism for this bounded model if positive-covariance paired worlds fail the registered improvement gate, or if zero/adverse covariance breaches the registered harm bound. If the positive gate fails while the variance prediction passes, classify as “variance reduction without useful decision benefit.” If the synthetic effect passes, the next experiment must measure real legal-state root covariance and exact coupling correctness before native implementation. Do not tune covariance strengths, gaps, sample counts, gates, or distributions after seeing results.

## Integrity and resource controls

Use an independent new deterministic seed block beginning at 6360001; fixed seed derivation per regime/gap/replicate; process all cells exactly once. The simulator must verify bounds, marginal means, declared covariance, identical per-arm marginals between arms, exact 768-observation accounting, and independent recomputation of every table from raw replicate summaries. No external helper, game collection, production code, default, champion, benchmark threshold, or Macondo seed is involved. Cap at 15 minutes; preserve partial output and report incomplete if exceeded. No replacement simulations after any result is inspected.

Before the implementation freeze, a 1,000-replicate-per-regime engineering smoke used seed 999 solely for array-shape, bounds, and branch feasibility. The observed paired-selection fractions (positive 0.996, zero 0.437, adverse 0.398) are excluded from all M636 statistics and gates; no registered parameters or criteria were selected from them. This smoke and exclusion are recorded in the implementation freeze.

## Provenance and reproduction

Mechanism sources and assumptions are recorded in `M-636_post_M635_research_slate.md`: Xie, Frazier & Chick (2016), *Operations Research*, DOI `10.1287/opre.2016.1480`; Russo (2016), PMLR 49. No source code is copied. The implementation and PRNG seed map must be frozen before the first Monte Carlo run. Reproduction command and hashes will be added to the result record.
