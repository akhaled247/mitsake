# M482 preregistration: decision-leverage pilot for posterior compute

## Question and hypothesis

M481 found that posterior rack worlds changed useful root actions in one state, while four state medians tied. Posterior entropy alone is not decision value. Russell and Wefald's value-of-computation framework suggests estimating whether a small computation can change the chosen action enough to justify more inference/search.

H482: an 8-world decision-leverage pilot, evaluating the frozen root slate under posterior and uniform rack samples, predicts the full-reference value of using the posterior on held-out game groups better than a training-fold mean. Specifically, its out-of-fold RMSE improvement is at least 20% over the fold-mean predictor and its Spearman rank correlation with full-reference leverage is at least 0.40. The pilot's median evaluator runtime must be below 250ms and p90 below 500ms for it to be a plausible search-control signal. This is a development screen, not a strength claim.

## Fresh public data and selection

- Collect five fresh games, seeds `20268178-20268182`, against pinned Macondo v0.13.8 `macondo-simming`, NWL23, using the verified seeded CGP helper with 16 simulation threads.
- Mitsake is the uniform-rack control configuration frozen from M476: Rust, 48 depth-2 trials, 12 `equity_score_union` candidates, max-score reply, legacy utility/transition, 6,000ms decision deadline and rollout cap, 250ms reserve, exact threshold 6, native warmup.
- Capture only the public transition, acting Mitsake rack, and normal engine telemetry. Do not serialize or feed Macondo's hidden rack to the analysis or engine.
- Run the frozen M310 public audit. Select the earliest eligible root per game and bag bin (61+, 31-60, 15-30, 0-14), preserving its public candidate-parity and live-action integrity checks. The 61+ opening is excluded from posterior analysis because it has no observed opponent move. Require all five games and at least 12 eligible non-opening states, with at least two eligible states in each of four game groups; otherwise mark infeasible and do not analyze leverage.

## Frozen evaluation

For each eligible state, construct the 64-particle normalized softmax posterior at tau 3 from public transitions only. Generate independent domain-separated pilot and reference rack sets; within each set, reuse the same sampled rack list across all root candidates.

- Pilot: 8 posterior-weighted racks and 8 public-uniform racks per state. Evaluate all candidates in the frozen M310 slate with the one-reply max-score legacy evaluator.
- Reference: independently generate 256 posterior-weighted and 256 public-uniform racks per state and evaluate the same candidate slate.
- Pilot leverage is `max_a Qpost_pilot(a) - Qpost_pilot(argmax_a Quniform_pilot(a))`.
- Reference leverage is the same expression using the independent 256-rack estimates. This is a model-conditional decision-value target, not realized game strength or hidden-rack truth.
- Use leave-one-game-out folds. Fit a one-feature ordinary least squares mapping from pilot leverage to reference leverage on four games; score the held-out game's eligible states. Compare pooled out-of-fold RMSE with the corresponding training-fold mean predictor. Report Spearman rank correlation, game-cluster bootstrap intervals, posterior ESS, bag bin, candidate count, and runtime descriptively.

## Gate and falsifiers

H482 receives a screen signal only if all correctness/data gates pass, the pilot runtime median/p90 gates pass, out-of-fold RMSE improves by at least 20%, and out-of-fold Spearman is at least 0.40. Otherwise reject this 8-world pilot as an allocation descriptor or classify it infeasible if data/correctness fails. Do not change sample size, folds, thresholds, evaluator, or target after seeing results. A passing five-game signal authorizes only a fresh 20-game exploration confirmation under a new preregistration and new seeds.

## Resource and promotion limits

Hard game collection cap: 7,200 seconds; one five-game batch, no retries or seed substitutions. Hard offline analysis cap: 7,200 seconds. Stop and archive partial results if a cap is reached. This is a diagnostic, not a competitive panel; no strength, adoption, or promotion inference is permitted. No defaults or champion changes.
