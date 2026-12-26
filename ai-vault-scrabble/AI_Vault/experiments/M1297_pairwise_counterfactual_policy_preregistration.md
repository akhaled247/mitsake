# M1297: disjoint pairwise counterfactual policy pilot

**Status:** prospective development-only train/holdout pilot. **Date:** 2026-12-22.

## Question and scope

Can a small linear pairwise model trained from on-policy terminal counterfactuals identify when the current SearchAgent root choice should be replaced by a legal max-immediate-score alternative on fresh held-out states? This is local policy-value evidence only. It cannot establish game strength against an external engine or authorize a default change.

## Fresh states and split

Generate at most the first eligible public decision per seed from current SearchAgent 6x4 local self-play on fresh NWL23/WESPA game seeds 12970001-12970048 (training) and 12970049-12970072 (held-out validation). At each decision with bag count 20-40, compare the actual SearchAgent move with legal native maximum-score play; freeze the first state per seed where both are plays and differ. State/action eligibility uses no terminal labels, winner, spread, hidden rack or bag order. M1296 and M1295 states and seeds are excluded.

Any implementation smoke uses local seeds 12970991-12971006 and separate output names; it is excluded from all model fitting and holdout analysis.

Require at least 24 training views and 8 held-out views; otherwise stop before fitting and report the eligible counts. No retries or seed replacement. Keep these development seeds out of all external strength panels and future confirmations.

## Paired terminal labels

For each frozen view, sample four independent legal opponent-rack/bag assignments from the actor-public unseen multiset. Within a world, pair the exact same assignment across champion root and max-score root, and across max-score/leave greedy and depth-1 SearchAgent 6x12 with a 200 ms decision cap. Both continuation policies control both seats from immediately after the root through terminal WESPA settlement. Actor-only public views govern decisions. Replay all traces; fail closed on illegal action, inventory mismatch, nonterminal cutoff, hidden-state leakage, incomplete pair or deterministic replay mismatch.

## Fixed model and analysis

For each train view, estimate max-score-minus-champion W/D points separately under both continuation policies. Use a training label only when both means are nonzero and have the same sign; label max-score preferred if both are positive, otherwise champion preferred. Require at least 20 stable training labels and at least six labels in each class before fitting.

Fit one ridge-regularized linear pairwise classifier with an intercept, deterministic CPU-only float64 batch gradient descent (2,000 steps, learning rate 0.05, L2 coefficient 1.0), and training-only standardization. Frozen feature difference vector (max-score action minus champion action): immediate score, static equity, tiles played, leave face-value sum, vowel-minus-consonant count in leave, duplicate-letter pair count in leave, and blank count in leave. No feature selection, hyperparameter tuning or held-out refit. Use `equity` and `remaining_letters` from the frozen current source; report feature and prediction cost.

On held-out views only, the model chooses between the two frozen legal roots. Primary validation statistic is model-selected minus champion W/D points, separately for each continuation policy, averaged within view and bootstrapped over held-out seed clusters (20,000 draws, fixed seed 12970101). Supporting measures: action-switch count, paired spread delta/CI, tie and label coverage, prediction runtime, and train/held-out class composition.

Advance to a separate implementation prototype only if both held-out continuation policies have mean W/D improvement >=+0.05 with 95% cluster-bootstrap lower bound >0, at least three distinct held-out switches, and all integrity gates pass. A failure closes this learner mechanism on this feature/pair definition; do not retune on the held-out set. Even a pass is not engine-strength evidence and does not authorize champion changes.

## Prior evidence and rationale

M1296 produced eight fresh views / 32 paired worlds: five views had nonzero action preference under both continuations and signs agreed on all five; max-score won one and lost four. This supports label feasibility but not a general preference. M1106 found continuation-sensitive signs on four older outcome-stratified views; M1102/M1243 fit absolute local value targets and did not show transfer; M1281's lower prediction error rarely changed actions and did not improve match points. M1297 uses a disjoint train/held-out split and terminal pairwise labels on current-policy states. It is grounded in [Bertsekas, Differential Training of Rollout Policies](https://web.mit.edu/dimitrib/www/Diftrain.pdf) and [Ross, Gordon & Bagnell, A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning](https://proceedings.mlr.press/v15/ross11a.html); these works do not validate this application.
