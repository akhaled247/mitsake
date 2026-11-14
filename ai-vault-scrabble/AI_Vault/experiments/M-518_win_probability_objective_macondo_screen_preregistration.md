# M518 preregistration: estimated win-probability objective screen

**Date:** 2026-11-13. **Class:** five-pair exploratory strength screen; not a promotion test.

## Why this hypothesis

M516-M517 tested a more expensive reply-selection policy. The public-state diagnostic was strong against K8 but not K4, and the integrated five-pair screen did not confirm, with one deadline violation. Stop that package. Test a different decision objective already implemented but without a recorded Macondo strength screen: rank depth-2 actions by estimated game-win probability rather than expected spread.

The opt-in `win_prob` objective maps projected spread to a normal-CDF win estimate using the existing frozen implementation: terminal states use exact win/loss/tie; otherwise sigma is `max(12, 18 + 8*sqrt(tiles_unseen))`, with an 8-point tempo offset. When win estimates are indistinguishable or saturated, spread equity breaks ties. This is a model-based objective, not empirical win-frequency estimation. Its calibration is uncertain; no parameters will be changed in this experiment.

H518 predicts that the nonlinear terminal objective improves spread against Macondo at the same compute budget by preferring actions whose score distribution better protects a win or creates a comeback. It may instead trade mean spread for more wins; therefore report W-D-L and paired spread together. The frozen project strength metric remains paired spread.

## Frozen comparison

- Control: EX-182 settings with `--search-depth2-objective spread`.
- Treatment: identical settings with `--search-depth2-objective win_prob`.
- Both use NWL23, depth 2, eight trials, 12 root candidates, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, exact endgame threshold 6, 1,200ms rollout-depth cap and total decision deadline with 300ms reserve, warmed native search, completed-action salvage and root order 0.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, explicit NWL23, one thread, 3,000ms context. Five common fresh seeds **20269638-20269642**, one game per arm per seed, identical seat assignment within each pair. Ten games total, no retries/replacements/pooling; 7,200s combined cap.
- All code, binaries, lexicon, Macondo helper/data, analyzer, preregistration and seed reservation must be frozen before outcomes.

## Integrity and analysis

Primary: paired treatment-minus-control spread, mean, paired t 95% CI (df=4), and sign counts. Also report W-D-L, each arm's spread, actual Mitsake/Macondo decision time, depth-2 full trials, cap hits, truncations and deadline overruns.

All ten games must finish legally without truncation/helper failure, and both arms must have zero Mitsake decision-deadline overruns. Any violation invalidates paired inference, retires the seeds, and cannot authorize confirmation. If integrity passes and paired mean spread is positive, one fresh 20-pair exploration confirmation may be preregistered. If mean is not positive, stop this implementation. No pooling with any prior experiment.

This screen and any exploration confirmation are discovery evidence only. They cannot clear an official rung or change the champion/defaults. Any adoption requires a separately locked package and fresh official-court seeds under existing promotion rules.
