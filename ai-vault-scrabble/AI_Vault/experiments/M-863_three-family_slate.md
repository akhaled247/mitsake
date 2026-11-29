# M863 three-family slate after M862

**Date:** 2026-11-22. M862 stopped before its runner and produced no algorithm result. M861 passed a finite POMCP mechanism gate but exposed a noisy root estimate below its exact value (.65136 vs .70) and large root-visit variation. This is diagnostic only. M794 remains the latest valid competitive screen; champion/defaults are unchanged. Apply `docs/spec/RESEARCH-DIVERSITY-POLICY.md` as part of the current open-discovery mission.

## Divergent explanations and candidates

| Primary family | Distinct hypothesis | Evidence, prior-art audit, and discriminating test | Information value / risk |
|---|---|---|---|
| Evaluation | Freeze each adaptively selected continuation policy, then estimate its root value on independent outcomes. This targets selection contamination in a changing tree, rather than fitting a cross-fitted rack-feature control variate. | M861 shows a root value anomaly but not its cause. M827/M828 cross-fitted action-control-variate transfer failed on six reachable roots (MSE +8.42%); do not repeat that estimator. A new stationary finite tree can isolate whether independent post-selection evaluation removes winner's-curse bias at matched calls. Prior sources: Double Q-learning separates selection and evaluation; adaptive holdout theory warns that adaptive reuse contaminates estimates. | Strong causal mechanism and a cheap exact oracle; transfer uncertainty is high because a frozen continuation policy may not match a live Scrabble tree. |
| Belief-state planning | Preserve a minimum posterior-particle quota per observation-history mode, using stratified resampling rather than global resampling. | M861 samples histories but does not protect low-probability posterior modes. Test exact root action regret and mode extinction in a fresh three-mode partially observed tree. This is not M840 rack/style calibration and does not reuse M861 streams. | Could address support loss; may not explain root-value downward bias, and may add sampling variance. |
| Search structure / compute allocation | Replace adaptive root UCT counts with a protected two-stage root race: allocate a fixed minimum to every candidate, then spend the remainder on the most uncertain root contrast. | The 768–4,770 M861 visit range is compatible with allocation instability. On a separate finite tree, compare equal-call root regret against UCT and uniform allocation; exact best action is available. | Directly attacks root starvation; repeated compute-allocation work lowers novelty and a synthetic race may not transfer to Scrabble branching. |

## Selection

Select the Evaluation hypothesis for a seed-free synthetic mechanism experiment. Its primary question is narrow: does independent evaluation of a frozen, data-selected continuation policy remove selection bias in its value estimate? M827/M828 are counterevidence and materially different control-variate methods; they are recorded as a reason to require a direct, independently sampled policy-value oracle and to treat decision regret as a separate diagnostic. The experiment cannot establish a Scrabble or strength improvement. No engine integration or default change.

## External source transfer

- H. van Hasselt, *Double Q-learning*, NeurIPS 2010, https://papers.neurips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf. Mechanism: use one estimator to select an action and an independent estimator to evaluate it, reducing maximization-induced overestimation under noisy action estimates. Original setting is tabular reinforcement learning; it does not establish that sample splitting improves search decisions at fixed compute. Small experiment: compare same-sample max-of-means with training/evaluation split on a finite continuation-policy tree. Falsifier: no reduction in selected-policy value error or an unacceptable decision-regret cost.
- C. Dwork et al., *Generalization in Adaptive Data Analysis and Holdout Reuse*, NeurIPS 2015, https://proceedings.neurips.cc/paper_files/paper/2015/file/bad5f33780c42f2588878a9d07405083-Paper.pdf. Mechanism: adaptively selecting an analysis based on reused holdout responses can invalidate later evaluation; their reusable-holdout method needs privacy/noise control and is not implemented here. Transfer: reserve a one-use independent evaluation stream after freezing the policy. Falsifier: independent evaluation does not improve policy-value error at equal total samples. No code is copied.

## Research perspectives recorded independently

- **First principles:** The target is the value of a *policy chosen by computation*, not the maximum of noisy estimates. Conditional independence of evaluation outcomes from policy selection makes the evaluation mean unbiased for that frozen policy; it does not ensure the selected root action is optimal.
- **Adversarial critic:** Sample splitting spends fewer outcomes on policy selection and can increase root decision regret. It can also merely hide bias by adding variance. Report absolute value error and exact decision regret separately; do not infer strength from unbiasedness.
- **Cross-domain / inventor:** Double estimators and holdout reuse suggest a freeze boundary between policy construction and value measurement. A Scrabble adaptation would need a fixed continuation-policy snapshot and independent legal worlds; this toy omits those conditions.
- **Experimental scientist:** Use a new exact table, paired RNG streams, fixed per-root call caps, a separate held-out confirmation block, and a bootstrap over independent streams. The runner has one frozen scenario; no parameter tuning.
- **Performance engineer:** The synthetic experiment is negligible relative to even one engine rollout. Its role is to falsify the statistical mechanism cheaply; it says nothing about implementation speed or overall engine cost.

## Lineage and disposition

Primary family is **Evaluation, utility, and learned value or policy models**. It advances the substantive-family streak after M862's Compute experiment. If the mechanism passes, the next task must be a new three-family slate before transfer. M860, M861, and M862 outcomes remain immutable; no seed or fixture is reused.
