# M632 preregistration: phase-conditioned Macondo choice likelihood

**Date:** 2026-11-14. **Primary family:** Data, opponent characterization, empirical behavioral models. **Family route:** follows two consecutive Evaluation/utility experiments; no changes to Mitsake's search defaults or champion are in scope.

## Hypothesis

The fixed Macondo v0.13.9 `softmax(static_equity/4)` action model is not stationary across the publicly observable bag-size phase. A two-phase model with one temperature for `bag_count_before >= 10` and one for `< 10`, selected only on training games from a frozen grid, will improve game-weighted held-out log likelihood of Macondo's actual legal plays over fixed T4.

This tests an action-prediction mechanism. Even a positive result does not show that using the model in search improves move quality or competitive strength.

## Frozen candidate family and selection

- Reconstruct all legal plays from Macondo's observed pre-choice rack and public board; identify the played action by exact board-delta matching.
- For each legal move `m`, compute the existing static equity and `log P(m) = equity(m)/T - logsumexp_j(equity(j)/T)`.
- Baseline is fixed T4 for every play. Candidate policy is T-high for `bag_count_before >= 10`, T-low for `< 10`.
- Each phase temperature is selected from `{2, 3, 4, 6, 8}` using only training games. Maximize the equal-game-weighted mean log likelihood. Deterministic ties prefer the temperature map with the smallest `abs(log(T_high/4))+abs(log(T_low/4))`, then ascending `(T_high,T_low)`.
- A phase must contain at least 30 eligible plays from at least 10 distinct training games to fit its temperature; otherwise that phase is frozen to T4. If both phases fall back to T4, the model-selection gate fails and there is no validation advancement.
- Exchanges are omitted from choice log likelihood but retained in integrity checks. Terminal playout settlement rows are scored using the uniquely replayed word score, not the settlement-adjusted score.

## Cohorts and execution limits

- Development: 40 fresh complete games, seeds **20270803-20270842**. Training uses **20270803-20270822**; validation uses **20270823-20270842**. No game or turn can appear in both splits.
- Conditional independent confirmation: 20 fresh games, seeds **20270843-20270862**, only if the frozen validation advancement criteria pass. The selected phase map is frozen; no refitting or recalibration.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, one helper thread, 12-second helper context. Collect with the unchanged EX-182 Mitsake control settings solely to generate legal reachable trajectories and Macondo rack labels.
- Stage deadlines: 7,200 seconds for the 40-game development collection and 3,600 seconds for the 20-game confirmation collection. Any timeout, crash, missing terminal game, integrity failure, or insufficient support retires the launched block; no replacement, retry, or pooling.
- All Python commands use `mitsake/.venv/Scripts/python.exe`. Before collection, assert the exact interpreter path and required native exports, including `last_depth2_root_movegen_ms` and `last_depth2_cvar_diagnostics`; freeze both executable and imported extension. The collector must capture output to files, stop process trees at the deadline, and expose no action scores until the complete block and hashes pass.

## Metrics and preregistered gates

Primary metric is the equal-game-weighted mean per-play held-out log-likelihood gain (phase model minus fixed T4), with 20,000 game-cluster bootstrap replicates. Development advances only with at least 15 complete validation game groups, at least 200 eligible validation plays, at least 50 plays in each phase, a selected map differing from T4 in at least one supported phase, mean gain at least **+0.02 nats/play**, and a 95% bootstrap lower endpoint greater than **0**. If the 95% upper endpoint is at most zero, classify evidence against the phase model; otherwise failure to advance is inconclusive or infeasible.

Independent confirmation requires the same minimum support, mean gain at least **+0.02 nats/play**, and 95% bootstrap lower endpoint greater than **+0.05 nats/play**. Upper endpoint at most zero is evidence against the frozen treatment; other misses are inconclusive. No threshold, split, phase boundary, candidate grid, or tie-break changes after any M632 outcome is viewed.

Report per-phase play/game coverage, selected temperatures, per-game deltas, cluster intervals, top-4/8/16 action coverage, log-score, support size, exchange counts, legal replay, terminal settlements, tile conservation, and runtime. The main conclusion is strictly action-prediction quality for this pinned opponent and state distribution. No strength, benchmark, default, champion, or EX-182 ladder inference is permitted.

## Falsification and limitations

The hypothesis is falsified on the registered domain if the independent confirmation's upper 95% endpoint is at most zero with support and integrity gates passed. A miss caused by too few late-phase plays is a cohort-feasibility result, not evidence that a phase effect is absent. A training-selected map that fails validation is overfit or unsupported; do not retune it on validation or confirmation data. Macondo's observed policy may differ from other configurations, budgets, lexicons, or human play.

## External mechanism and provenance

Richards and Amir's Scrabble opponent model combines a hypergeometric rack prior with the likelihood of the observed action; its reported experiment used TWL06 and an older Quackle build, so it motivates action-likelihood modeling but does not establish M632's phase effect. M565 independently confirmed fixed T4 over score-only T8 for current Macondo (+0.483 nats/play; 95% game-cluster interval [+0.301,+0.655]); M615's generic online mixture failed its advancement gate. M632 changes the covariate structure and uses entirely fresh games. No external source code is copied. Source: [Richards & Amir, IJCAI 2007](https://ijcai.org/proceedings/2007/239).

## Implementation and analysis order

1. Audit collector compatibility and implement distinct M632 artifacts; do not edit historical M565/M615 scripts.
2. Add deterministic scorer fixtures for stable log-softmax, phase assignment, game-group split, action replay, and tie-breaking.
3. Freeze preregistration, scripts, data/runtime/opponent, exact repository virtualenv, native extension, candidate grid, seeds, and analysis code before collection.
4. Collect both development splits with outcomes sealed, then verify full hashes, panel/turn seed coverage, terminal games, unique legal replay, rack isolation, and tile conservation.
5. Only after integrity passes, fit on the frozen training games and evaluate once on validation. Collect the independent block only if the frozen gate passes.
6. Never alter EX-182, production defaults, champion, or official rung based on this diagnostic.
