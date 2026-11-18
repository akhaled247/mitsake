# M716 preregistration: context-by-action value interactions

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after M715 Data protocol failure; M715 produced no decision result). **Class:** local decision-value diagnostic; no strength or production claim.

## Motivation and hypothesis

The M714 action-value model is additive linear regression over 33 features. Within one root, any root-only feature has the same value for every action and therefore cancels from predicted action ranking. Its bag count, score difference, board occupancy, and legal-action count cannot change the relative ranking of score, leave, bingo, or exposure features. This excludes phase-dependent move tradeoffs by construction.

**Hypothesis:** A preregistered compact set of eight context-by-action products, fit by the same standardized ridge objective and alpha 10.0 on the same M714 development examples, will select lower-regret actions than static equity on fresh roots drawn from the same Random-vs-Greedy source process.

This tests a feature-representation mechanism, not a retune of alpha, data split, or thresholds. The M714 additive model is retained as a paired mechanistic comparator. M714 heldout values, actions, and intervals are forbidden from training, feature selection, threshold choice, or M716 analysis. M715 roots, transient comparisons, and seeds are also forbidden.

## Frozen treatment and model construction

Use the exact 33 M714 base features in their frozen order. Append exactly these eight products, with the indicated base-feature indices:

1. `(bag_count / 86) * score` = feature 11 x feature 1
2. `(bag_count / 86) * leave_value` = feature 11 x feature 10
3. `(bag_count / 86) * tiles_played` = feature 11 x feature 2
4. `(bag_count / 86) * bingo` = feature 11 x feature 3
5. `(score_difference / 800) * score` = feature 13 x feature 1
6. `(score_difference / 800) * leave_value` = feature 13 x feature 10
7. `(board_tile_count / 225) * exposed_premium_squares` = feature 12 x feature 32
8. `(legal_count / 300) * exposed_premium_squares` = feature 14 x feature 32

Do not add, remove, transform, or select interactions after seeing M716 values. Standardize all 41 columns from the 480 M714 development action rows only; zero-variance scales become 1. Fit one deterministic ridge model with fixed alpha **10.0**, using the M714 development `target_means`. No M714 heldout or M715 data. Treatment ranks by predicted target mean, ties by lowest candidate index. Static-equity baseline chooses maximum feature 0 within the same support. The additive comparator is the exact frozen M714 model file and coefficients.

## Fresh heldout cohort

Generate local NWL23 RandomAgent-vs-GreedyAgent roots using the M714 public-state protocol: alternate seats/profile assignment by source-seed parity; first eligible root per completed source game; turn 8-40, bag 1-80, acting rack size 7, opponent rack nonempty, and 12-40 legal plays. Persist only public state, acting rack, public unseen multiset, public history, and source seed/turn.

- Fresh M716 source frame: **7160201-7160500**; one heldout cohort of **20 roots**; max 300 source games.
- Use exactly the first 20 eligible roots by ascending seed. If the fixed frame yields fewer than 16 roots, stop infeasible; no extension, replacements, eligibility edits, or retries.
- M714 development roots are training data only and are not part of M716 evaluation. The M716 roots and all their reference values are fresh and held out from model fitting.

## Counterfactual evaluation and budgets

For each root, freeze the first 12 unique legal actions from native `equity_score_union`, with exact Python/Rust order parity. Every action receives 128 common opponent-rack worlds sampled without replacement from the public unseen multiset, and the same deterministic evaluator seed within each world. Use the exact frozen M714 `native_diagnostic_depth2_trial_value` evaluator. Exactly 1,536 native calls/root; <=180 seconds/root and <=14,400 seconds for the split. Require at least 16 complete roots for inference.

Before any M716 seed reservation, verify: exact interaction schema and arithmetic; synthetic context interactions can reverse ranking where the frozen additive context-only features cannot; numerical ridge recovery and tie rules; physical-multiset world sampling; exact candidate parity and legality; board immutability and native fixed-world repeatability; exact call schedule/common random numbers; RNG-ID uniqueness/disjointness from M714 and M715; source-game uniqueness; model/data lineage; and a seed-free runtime probe. Freeze preregistration, amendment history, code, venv, lexicon, native binary, M714 development dataset, and M714 additive model before seed use.

## Metrics and decision rules

Primary contrast: **contextual-ridge minus static-equity simple regret**, equal-weighted over roots, against the same 128-world best-action reference on the fixed top-12 support. Report the paired contextual-minus-additive contrast as the mechanism diagnostic, but do not substitute it for the primary gate. Compute a 10,000-replicate root-cluster percentile bootstrap with fixed seed **7160001**. Report all three arm regret distributions, per-root choices, oracle-match rates, profile/seat strata, prediction/inference p95, and exact calls.

- Advance the contextual-value diagnostic only with >=16 roots, contextual-minus-equity mean regret <= -1.0 point/root, and bootstrap 95% upper endpoint <0, with all integrity and call-budget checks passing.
- Evidence against only if >=16 roots and the primary bootstrap lower endpoint >0.
- Otherwise classify inconclusive. Model inference p95 <=100ms is a separate feasibility guard.
- Report contextual-minus-additive point estimate and interval to show whether the interaction mechanism changed decision quality; it cannot override a failed primary gate.

The finite reference is the best action among the same 12 candidates, not a full-legal or game-theoretic oracle. No result from this local evaluator diagnostic establishes competitive strength, defaults, champion status, or Macondo ladder progress. SearchAgent integration requires a new fresh matched-compute Macondo panel under EX-182 and champion gates.

## External transfer and provenance

M714's external audit and `M-715_external_research_audit.md` record primary decision-focused learning sources. Yamao et al. (UAI 2026) propose regret-based learning under measurement and deployment uncertainty; M716 borrows only the principle that prediction loss and decision regret differ. It uses a small hand-specified interaction map, not their Wasserstein robust objective or algorithm. No external code or weights are copied.

## Seed and promotion boundary

Reserve the M716 local frame only after all Tier1, seed-free runtime, source/native/data/model freeze gates pass. No M714/M715 seed reuse, heldout tuning, production changes, or promotion is authorized.
