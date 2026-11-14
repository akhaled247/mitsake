# M519 preregistration: empirical win/loss objective screen

**Date:** 2026-11-13. **Class:** five-pair exploratory strength screen; not a promotion test.

## Hypothesis

M518's existing normal-CDF win-probability objective was valid to run and increased full depth-2 trial count slightly, but did not pass the positive paired-spread screen. Its fixed Gaussian margin/variance model remains uncalibrated. H519 tests a distinct objective: rank moves by empirical terminal win/draw/loss outcomes from rollout trajectories, avoiding the parametric normal approximation. At only eight trials per root move this estimator may be noisy; the Macondo screen will test whether any direct terminal-utility advantage survives at equal compute.

## Frozen comparison

- Control: EX-182 settings with `--search-depth2-objective spread`.
- Treatment: identical settings with `--search-depth2-objective empirical_win_prob`.
- Both use NWL23, depth 2, eight trials, 12 root candidates, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, exact endgame threshold 6, 1,200ms rollout-depth cap and total decision deadline with 300ms reserve, warmed native search, completed-action salvage and root order 0.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, explicit NWL23, one thread, 3,000ms context. Five common fresh seeds **20269643-20269647**, one game per arm per seed and identical seat assignment per pair. Ten games total; no retry/replacement/pooling; 7,200s combined cap.
- Freeze all code, helper/data, lexicon, analyzer, test/build evidence, preregistration and fresh seed reservation before outcomes.

## Integrity and analysis

Primary screen metric is treatment-minus-control paired spread mean, two-sided paired t 95% CI (df=4), and sign counts. Also report arm W-D-L, actual decision time, completed depth-2 trials, cap hits and integrity.

All games must finish legally without truncation/helper failure, and each arm must have zero Mitsake decision-deadline overruns. Any violation invalidates paired inference and retires the seeds. If valid and paired mean spread is positive, one separate fresh 20-pair exploration confirmation may be preregistered. If the mean is not positive, stop this unchanged objective. No pooling with M518 or other cohorts.

This is discovery evidence only. It cannot clear an official rung or alter production defaults/champion; any adoption requires a separately locked candidate and the existing official EX-182 promotion court.
