# M1138: does KLV2 leave value track post-refill bingo availability?

Status: registered before inspecting/selecting the new views or evaluating rollout utility. Diagnostic only; no engine source, defaults, matches, or official seeds.

## Question

M1137 found that adding a fixed KLV2 leave bonus rarely changed the rollout choice and did not improve its heldout proxy. Before designing a separate bingo-potential feature, test whether KLV2 leave value at least tracks the chance that a legal move leaves an intrinsically bingo-capable rack after the actor refills.

## Frozen cohort and selection

Use only M1126 depth-2 Mitsake public decision traces from clusters 37-40. Select the earliest eligible legal-play decision in each cluster for each of early (bag >=45), middle (20-44), and late (7-19) phases. This yields 12 views nested in four clusters; the four clusters, not 12 views, are the independent sampling units. Selection may use public actor view, phase, legal action, cluster, and trace order only. Do not inspect outcomes or Quackle's rack. Require at least six legal plays per view and verify the recorded action is legal. Freeze view/action hashes and the six highest static-equity legal roots before drawing samples.

## Measurement

For each of six roots per view, compute KLV2 value of its retained pre-refill leave. Draw 128 deterministic, common-within-view samples of the number of refill tiles needed to return to seven, without replacement from the public unseen pool. For each resulting seven-tile rack, generate legal plays on an empty board and record whether any seven-tile bingo exists. All roots in a view share each sampled draw prefix. Assert public inventory conservation and seven-tile final racks.

Primary descriptive association: within-view Spearman rank correlation between KLV2 leave value and estimated post-refill intrinsic bingo probability; summarize the 12 views equally and report a cluster bootstrap interval by resampling the four clusters (10,000 replicates; seed 1138). Also report overall and phase-level KLV/bingo correlations, rates, and Monte Carlo uncertainty. Do not use M1126 outcomes in any metric.

A positive predictor signal requires mean within-view Spearman >=0.20 and cluster-bootstrap 95% lower bound >0. The four-cluster interval is exploratory and may be unstable. If it fails, do not tune another KLV root bonus from this cohort. A pass only motivates a distinct, prospective policy screen; it cannot support strength claims, production integration, or champion promotion.

## Integrity and artifacts

Complete a full cohort/root preflight before any rack sampling. If any of the 12 views is ineligible, stop without replacing after partial evaluation. No official seed reservation. Persist frozen manifests, per-root sampled outcomes, summary, and closeout. All NWL23/KLV2 access remains local.
