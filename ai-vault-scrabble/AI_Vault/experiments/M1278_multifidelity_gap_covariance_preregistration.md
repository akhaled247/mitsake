# M1278: paired shallow/deep action-gap feasibility

Outcome-blind diagnostic only. This is not a game-strength claim and cannot alter defaults.

## Question and frozen method

Does one production-style legacy depth-1 sample predict the *action gaps* of a legacy depth-2 sample on the same public hidden world, at enough lower cost to make a fixed-beta (beta=1) multi-fidelity estimate useful?

Use the eight frozen M1277 public views and their same six-root production equity pool as a diagnostic fixture; M1277's model choices and reference values are not inputs. For every root, draw 96 fresh opponent racks from the public unseen pool using seed namespace 127808041. Evaluate depth 1 with Mitsake's existing `_rollout_trial_value` legacy path and depth 2 with the existing native legacy diagnostic. Roots share each sampled rack and diagnostic RNG seed. No terminal game outcomes or hidden information are used.

Worlds 0–31 are covariance calibration, 32–63 are estimator samples, and 64–95 are an independent reference set. Report pooled pairwise action-gap correlation and correction variance, plus per-view values. Measure both per-world costs. At a budget equal to 24 paired depth1+depth2 evaluations per root, compare pure depth1 and pure depth2 with a fixed-beta estimator using 12 paired samples and spending the remaining budget on additional depth1 samples. Estimate selected-root regret against the independent reference means using 2,000 deterministic bootstrap resamples of the 32 estimator worlds and preserve pairing in every resample. Report the empirical-data limitation.

Advance only if median absolute gap correlation is at least 0.5, median correction variance is below depth2 gap variance, the multi-fidelity estimator reduces selected-root regret versus pure depth2 at equal measured cost, and all paths complete. This is a feasibility screen, not a promotion gate.

## Integrity

M1277 views are reused only as fixed roots; all M1278 hidden-world racks and RNG seeds are new and disjoint. The independent reference consists only of M1278 worlds 64–95. Do not read M1253 outcomes. Preserve hashes, root IDs, world seeds, raw paired values and timing data.
