# M748 post-disposition three-family slate

**Date:** 2026-11-20. M747's rank-coverage support did not help in stable or moderate synthetic regimes, where scalar control already contained the full-reference best action. It produced a large gain only under deliberately reversed pilot/deep rankings. Root-support streak=1. Preserve all M747 cases; do not tune on them.

## Independent investigations

### A. First-principles theorist

The key unresolved variable is not whether conditional coverage can change the action pool; it clearly did. The unresolved variable is whether real Scrabble one-reply pilot values have conditional rank reversals relative to deeper hidden-rack values, often enough that preserving scenario-specific actions changes the selected move. A direct rank-transfer study on fresh legal Scrabble states can resolve that before any engine integration.

### B. Adversarial critic

The synthetic rank-reversal regime may be contrived. The stable regime was ceiling-limited because the scalar control always included the oracle best; that does not predict root coverage on realistic boards. Conversely, selecting only unusual worlds can overfit pilot noise. The next study must use fresh public Scrabble roots, disjoint pilot/validation racks, the actual production-aligned native evaluator, fixed candidate width, exact call accounting, and no tuning on M747 synthetic values.

### C. Cross-domain researcher

Problem-driven scenario methods judge decisions by their downstream objective consequences rather than distribution similarity. M746 showed proxy-distance compression alone did not generalize across noise levels. M747 suggests testing action-rank transfer directly: compare pilot and deep action ordering across hidden worlds, then score fixed support selectors on independent heldout worlds. This is a diagnostic adaptation of decision-focused scenario evaluation, not a new claim from the source papers.

### D. Algorithm inventor

Candidate A: conditional top-rank coverage over the 64 highest static-equity legal plays, using cheap one-reply hidden-rack pilot values to construct a 12-move support; preserve the static-equity anchor. Compare against scalar pilot top-12, then measure both supports with the same deep evaluator on independent hidden-rack worlds. Report whether any gain occurs specifically when pilot/deep rank correlation is low or reverses.

### E. Experimental scientist

Use a fresh development root set and a separate confirmation root set if feasibility allows. Freeze one-reply proxy, support rules, world sampling, native backend, and deep evaluator before seeing values. Primary metric is per-root selected-action regret against the full 64-action heldout reference; secondary mechanism metrics are Spearman rank correlation, top-3 recall, and support coverage. Root-game clusters are the inferential unit. Falsify transfer if treatment misses the equal-call regret gate or its benefit is confined to post hoc low-correlation strata.

### F. Performance engineer

The expensive components are generating 64x pilot values and validating 12 actions across independent rack worlds. Run a one-root feasibility gate first, with a hard wall/RSS cap and complete counters. If candidate-pool creation or the pilot pass approaches the deep evaluation cost, stop before collecting roots. Use batched native evaluation only if exact scalar parity is available.

## Candidate comparison

| Candidate | Primary family | Mechanism and falsifier | Evidence / information value | Cost and uncertainty |
|---|---|---|---|---|
| A. Real Scrabble pilot/deep conditional-rank transfer | Root candidate generation and action support | Test whether scenario-conditional pilot ranks identify moves that improve independent deep heldout support regret at fixed width and calls. Falsify on no advancement, rank-transfer absence, or cost failure. | Directly determines whether M747's rare rank-reversal gain exists in actual legal Scrabble positions. High information value before changing move support. | Medium/high; fresh root generation and thousands of native evaluations per root. |
| B. Fresh calibrated win-probability surface | Evaluation, utility, and learned value/policy models | Fit only on fresh full-game outcomes and assess sealed game-cluster log loss/Brier for score/tiles features. Falsify if calibrated model misses preregistered prediction gates. | M743 never reached fitting, so its predictive claim remains open; one valid smoke did not establish stable data collection. | High collection/analysis cost; CGP helper startup failure risk. |
| C. Rack posterior with explicit confidence abstention | Belief state, rack inference, and hidden-information modeling | Compare calibrated action-conditioned rack posterior to public-uniform sampling; abstain to uniform when ESS/calibration gates fail. | Addresses M697 runtime failures and M739 conditional-logit failure with a different abstention mechanism, but prior evidence lowers expected success. | High; fresh rack-label collection and precise privacy/integrity checks. |

## Selection

Select **A as M748**, primary family Root candidate generation and action support. M747's rank-reversal effect is informative only if the same pilot/deep mismatch occurs in real game states. This follow-up changes the evidence domain and tests external validity before any policy claim; it does not tune the synthetic selector. First audit native one-reply and deep-value hooks, then preregister a seed-free single-root feasibility gate. No Macondo seeds are reserved.

## Source transfer and provenance

- Keutchayan, Ortmann, and Rei, “Problem-Driven Scenario Clustering in Stochastic Optimization,” arXiv:2106.11717v1, https://arxiv.org/abs/2106.11717v1. Transfer is limited to judging scenario/action approximations by downstream implementation error. M748 measures heldout action regret and rank transfer in Scrabble; it does not import their clustering algorithm or results.
- M747's synthetic result is used only to motivate the falsifiable domain-transfer question. No M747/M746 data, matrices, roots, seed streams, or outcomes are reused for fitting or evaluation.

No benchmark, champion, production default, EX-182 threshold, or Macondo seed policy changes. Next fresh Macondo seed remains 20297180.
