# M714 preregistration: multi-policy counterfactual value distillation

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after M713 Compute). **Class:** local move-identification diagnostic; no competitive-strength or promotion claim.

## Prior evidence and hypothesis

M664 trained from terminal outcomes of logged chosen actions and found a heldout outcome-model NLL gain of +0.014116 nats/decision, below its +0.02 adequacy gate. Its disposition correctly identifies the missing counterfactual: alternate legal moves in those same positions were unlabeled. M657's collection never started, so it supplies no model evidence. M713 found that common future worlds reduced descriptive action-selection regret versus independent worlds (heldout mean 0.103 versus 0.689; mean pairwise difference-variance ratio 0.445), while its covariance gate added nothing over unconditional pairing. This motivates paired-world target generation, but does not validate a learned evaluator.

**Hypothesis:** A compact action-value model trained on counterfactual depth-2 returns for legal actions from varied self-play policies will select lower-regret actions than static equity on new legal roots, within a fixed 12-action support. The target is the expected return of the frozen `native_diagnostic_depth2_trial_value` evaluator, not final game strength. This tests whether counterfactual labels teach the model useful value beyond static equity, not whether it can reproduce logged policy choices.

## Frozen model and features

For each public root, use the first 12 unique legal actions from the Rust `equity_score_union` candidate pool, with exact Python/Rust order parity. Features are computed only from public root state, acting rack, and candidate move:

1. Static equity and immediate score; tiles played; bingo indicator; leave length, vowel count, consonant count, blanks, high-value tiles, duplicate-letter count, and leave value.
2. Root context: bag count, board tile count, player score difference, legal-action count, occupied premium counts by type, and occupied squares in each board quadrant.
3. Move geometry: orientation, span, centroid row/column, newly covered premium counts, number of new cross words, and number of newly exposed adjacent premium squares.

Fit one deterministic ridge regressor, with each feature standardized using development action rows only and fixed L2 alpha **10.0**. No architecture or hyperparameter selection is allowed after development values are visible. At inference, rank the 12 actions by predicted mean return; lower candidate index breaks exact ties. The baseline selects the maximum static-equity action from the same 12-action support.

## Counterfactual target procedure and budgets

At each development root, evaluate every one of the 12 legal actions on **24 shared discovery worlds**. Each world samples an opponent rack without replacement from the public unseen multiset; the frozen native depth-2 evaluator receives the same rack and deterministic transition seed for every action. This yields exactly 288 native calls/root. Labels are the per-action arithmetic mean of those 24 returns. Common scenarios reduce label noise without changing the target distribution.

At each heldout root, do not evaluate a model-selected action using training worlds. Use **128 disjoint shared reference worlds/action** (1,536 calls/root) for every one of the 12 actions. The independent reference is the best of this same frozen 12-action support under the 128-world means; it is a decision-value oracle for this diagnostic, not a game-theoretic or full-legal-move oracle. Discovery and holdout RNG IDs are SHA256-labeled, unique, and disjoint. The model's heldout predictions, inference time, candidate support, and reference regret are recorded.

## Cohort and split

Generate public NWL23 roots from deterministic RandomAgent-vs-GreedyAgent games; alternate seats and generator assignment by seed parity. Capture the first eligible root/game with turn index 8-40, bag count 1-80, seven-tile acting rack, 12-40 legal plays, nonempty opponent rack, and valid public unseen inventory. Use one root per source game. Serialize board, acting rack, public unseen multiset, scores, bag/rack sizes, public history, and legal count; never serialize the hidden opponent rack or ordered bag.

- Development frame: local seeds **7140201-7140500**; fixed quota **40 roots**.
- Heldout frame: local seeds **7141001-7141300**; fixed quota **20 roots**. Collect only after the development model and development analysis are frozen.
- The first eligible root per game is selected from public information before action-value calls. Each split stops at quota; if its fixed frame fails quota, stop as infeasible. No replacements, extensions, or eligibility edits.

## Correctness and staged gates

Before seed reservation, Tier1 must verify: (a) exact feature-vector schema and deterministic output; (b) physical-multiset rack sampling and public inventory; (c) move legality and Python/Rust candidate-order parity; (d) repeated fixed-world native values are identical and do not mutate the board; (e) every development action receives exactly 24 labels and every heldout action exactly 128 references; (f) all actions within a root share the registered world and transition seeds; (g) heldout IDs do not overlap any discovery ID; (h) synthetic linear targets are recovered to preregistered numerical tolerance by the ridge fitter; and (i) a model trained on the synthetic fixture chooses the known best action.

Freeze the exact source, Python environment, lexicon, and loaded native binary before invoking a registered seed. Run development first. Require all 40 roots and exact target counts, with <=180 seconds/root and <=14,400 seconds/split. Freeze the trained model, development results, and source hash before collecting heldout roots or computing any heldout values. If fewer than 32 development roots complete, stop without heldout. Heldout runs once; at least 16/20 complete roots are required for a primary diagnostic. On any timeout, nonfinite output, incorrect invariant, or budget mismatch, preserve the terminal status and do not replace roots or widen caps.

## Metrics and decision rules

Primary metric: per-heldout-root **model-minus-static-equity simple regret**, equal-weighted across roots. Report each arm's mean/median regret, oracle-match rate, selected action, candidate support, native-call count, feature/model inference time, label-generation time, and model fit residuals. Compute a 10,000-replicate root-cluster percentile bootstrap with fixed seed **7140001**.

Advance this value-distillation mechanism diagnostic only if at least 16 heldout roots complete, mean model-minus-equity regret is **<= -1.0 point**, the bootstrap 95% upper endpoint is below zero, and every root has exact registered calls and finite predictions. Evidence against requires the 95% lower endpoint above zero. All other outcomes are inconclusive. Development values do not count toward the primary claim. No retuning on heldout and no population-strength estimate.

The 100ms/root model feature-plus-inference p95 is a feasibility guard, reported separately from the regret gate. Any later SearchAgent integration or strength comparison requires a new preregistration, fresh Macondo seeds, matched EX-182 settings, and existing promotion criteria.

## External transfer and limits

Word Freak's public project describes self-play-generated positions and a neural evaluator, but its reported single BestBot win lacks a reproducible match protocol; treat this as a research lead, not evidence. BestBot's author reports multi-ply Monte Carlo with Welch-test pruning and large self-play-derived leave/win models. M664 shows why logged-action outcome labels alone do not supply counterfactual values. The smallest transferable idea is to label alternate legal actions using a frozen search evaluator and common stochastic futures, then measure heldout decision regret. No external code, weights, or data are copied. Details and source versions/URLs are in `M-714_external_and_source_audit.md`.

## Seeds and promotion boundary

Reserve local frames only after focused Tier1 and source/native freeze. No Macondo strength seeds, EX-182 panels, default, champion, or official ladder settings are changed. This experiment cannot promote a value model; any decision-value or strength effect requires an independent, fresh, preregistered panel.
