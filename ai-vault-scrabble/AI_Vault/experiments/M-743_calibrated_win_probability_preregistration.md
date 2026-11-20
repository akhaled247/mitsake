# M743 preregistration: calibrated margin-and-tiles win probability

**Date:** 2026-11-19. **Primary family:** Evaluation, utility, and learned value/policy models (family streak 1 after Search M742). **Class:** predictive model development and held-out validation. This registration makes no direct playing-strength or promotion claim.

## Question and hypothesis

Does Mitsake's fixed win-probability surface accurately estimate eventual NWL23 win probability from public score margin and tiles remaining, and can three-parameter calibration improve its out-of-sample log loss without worsening Brier score?

Mitsake currently uses a normal-CDF approximation with `sigma = 18 + 8*sqrt(tiles_unseen)` and tempo offset 8 points, plus a separate empirical binary win-rate objective. M743 tests whether a fitted monotone surface

`p(win | margin, tiles) = Phi((margin - tau) / (alpha + beta*sqrt(tiles)))`

better calibrates eventual game outcomes. Constraints: `-30 <= tau <= 30`, `5 <= alpha <= 60`, `0 <= beta <= 30`. Fit all three parameters by minimizing seed-cluster-balanced log loss on the training split only. Exclude pre-decision states with zero tiles unseen because they need not yet be terminal; a truly terminal search leaf retains exact terminal score-sign handling with ties = 0.5.

**Predicted mechanism:** the fixed `tau=8, alpha=18, beta=8` may misstate tempo and score variance for actual Macondo-simming play. A calibrated conditional outcome surface can improve the meaning of the existing win-probability objective when it is applied to shallow-search continuation states. M743 tests predictive accuracy only; even a better predictor may not improve move choice or match results.

## External source transfer

Jason Katz-Brown, [How Quackle Plays Scrabble](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html). Mechanism described: estimate win percentage from point differential and total tiles left, averaging these values across simulated continuations; the lookup was estimated from Quackle-vs-Quackle games. Assumptions include the calibration population being relevant to deployment and score/tile count being sufficiently informative. The original document describes a Scrabble implementation, but does not establish transfer to Mitsake or current Macondo configurations. Smallest test: fit a three-parameter monotone surface on fresh Mitsake-vs-Macondo data and evaluate once on held-out seed clusters. No Quackle source, table, weight, or game data will be copied.

Kräkel (2008), [Optimal risk taking in an uneven tournament game](https://doi.org/10.1016/j.jmateco.2008.02.002), derives lead-dependent risk behavior under a particular two-stage tournament model. Its assumptions do not define Scrabble's objective; it motivates conditioning strategic choices on lead only as a hypothesis. M743 instead calibrates actual win outcomes empirically.

## Data collection court and seed reservation

Collect **200 complete games** as 100 adjacent seat-swap pairs against pinned `macondo-simming` v0.13.8 + NWL23/KWG/CGP, using the frozen EX-182 Rust court:

- `--seat-swap-pairs --games 200`, base seed `20297080`, yielding 100 game-seed clusters `20297080-20297179`.
- Rust backend, NWL23, depth 2, 1,200ms rollout cap, 12 candidates, 8 requested trials, `equity_score_union`, uniform rack model/allocation, max-score reply, legacy transition and utility, spread objective, exact endgame threshold 6, current score-sacrifice guard.
- Seat assignment reverses within each pair; both games share the seeded tile deal. Preserve panel JSON and turn JSONL. Do not capture actual racks, hidden bag order, or full public-view dumps. Telemetry features are limited to public pre-decision score margin, bag count, public opponent rack size, seed cluster, game index, seat, and eventual game score-rate label.
- All 100 seed clusters are reserved for model development/validation only and are retired from future strength panels. This is not an EX-182 confirm and cannot clear a rung. If the panel has an incomplete/truncated game, integrity failure, or exceeds the 8-hour hypothesis wall budget, stop and report the data collection failure; do not replace seeds.

This block begins at the repository's next fresh Macondo seed. No M738/M739 data or labels, M742 fixture/payoffs, historical promotion holdouts, or prior test outcomes may be used for fitting or analysis.

## Frozen game-cluster split and model fit

Partition the 100 distinct game seeds before reading any outcomes: sort seed IDs, shuffle with Python `random.Random(743)`, then assign the first 60 to train, next 20 to validation, last 20 to sealed test. Keep both seat-swap games in the same split. Record the split manifest before outcome analysis.

For each Mitsake decision with `tiles_unseen > 0`, define `margin = search_score_before - opponent_score_before` and `tiles_unseen = bag_count_before + opponent_rack_size_before`. Label each state with the terminal game score-rate for the search player: 1 for win, 0.5 for draw, 0 for loss. Exclude incomplete games. A game contributes the equal-weight mean loss across its search decisions; each seed cluster contributes the equal-weight mean of its two seat-swapped game losses. This prevents long games and duplicated turns from dominating the fit.

Fit `(tau, alpha, beta)` once by bounded maximum likelihood on train clusters only, using the objective and bounds above. Validation is integrity-only and descriptive; it cannot select another link, feature, optimizer, or parameter bound. Freeze fitted coefficients, feature extraction, and scorer before opening the test split. Evaluate the sealed test exactly once.

## Primary metric and gates

- **Primary:** paired held-out per-seed-cluster log-loss difference, calibrated model minus current fixed surface. Lower is better. Compute a two-sided 95% percentile bootstrap interval from 10,000 PCG64 seed-cluster resamples (bootstrap seed 743).
- **Guardrail:** held-out per-cluster Brier-score difference, calibrated minus baseline. Pass only if the 95% interval upper endpoint is <= +0.005.
- **Support the predictive hypothesis:** primary log-loss interval upper endpoint < 0, the Brier guard passes, test predictions are finite and within [0,1], and integrity/state counts pass.
- **Evidence against useful calibration:** log-loss interval lower endpoint >= 0, or the Brier interval lower endpoint > +0.005.
- **Otherwise:** inconclusive. Do not retune on validation/test, change split, add features, or repeat the same holdout.

Report by tiles-unseen bands 0-10, 11-25, 26-45, and 46+, but do not use subgroup outcomes to retune. Report calibration plots and coverage descriptively. No state-level labels or fitted parameters are published before the source model and test analysis are frozen.

## Correctness, runtime, and source freeze

Before collecting the reserved seeds, implement and freeze a collector/analyzer that:

1. Verifies all 200 games completed, each cluster contains both seat swaps, seed and opponent provenance match, and the panel/turn logs agree on final scores.
2. Emits only the registered public features and terminal labels; rejects hidden rack contents, ordered bag, or forbidden M738/M739 fields.
3. Recomputes the baseline probability exactly from the registered formula and handles zero tiles by terminal score sign.
4. Fits only train clusters, persists a checksum of the fitted model before opening test labels, then scores the test once with clustered bootstrap.
5. Runs within the 8-hour hypothesis cap and preserves raw panel/turn artifacts and derived manifests reproducibly.

No production/native/CLI objective is changed under M743. Passing this prediction study authorizes only a new preregistration for opt-in engine integration and fresh competitive testing; it does not authorize defaults, champion, or promotion changes.

## Reproduction and provenance

The frozen panel uses `mitsake/scripts/ex043_macondo_panel.py` with `--seat-swap-pairs --games 200 --base-seed 20297080 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union`, plus `--turn-jsonl-out` and unique M743 output paths. Pin engine, helper, lexicon, interpreter, opponent versions, source hashes, and analyzer before the first seed. Record actual wall/decision compute; no production default change.
