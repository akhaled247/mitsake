# M719 preregistration: root-normalized pairwise action ranking

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value or policy models (streak 1). **Class:** fixed-support local decision-value diagnostic; no competitive strength or promotion claim.

## Hypothesis and mechanism

M714 trained a ridge regressor on absolute counterfactual depth-2 returns and did not advance over static equity. M716 added fixed context-by-action interactions and was inconclusive. This experiment tests a distinct objective: a root-normalized pairwise logistic ranker, trained to order actions from their within-root counterfactual value differences, will have lower fresh-root simple regret than both static equity and the unchanged M714 ridge model. Within-root differences remove root-specific return offsets; normalizing pair weights to total one per root prevents roots with more informative/non-tied pairs from dominating training.

The transfer source is Mandi et al., “Decision-Focused Learning: Through the Lens of Learning to Rank,” ICML 2022, PMLR 162, https://proceedings.mlr.press/v162/mandi22a.html. The paper derives pointwise, pairwise, and listwise ranking losses over subsets of feasible solutions. Its results concern combinatorial predict-then-optimize tasks, not Scrabble or hidden racks. M719 adapts pairwise loss to each Scrabble root's legal action support; no code, weights, or labels outside the explicitly permitted M714 development split are copied. Its official implementation is GPL-3.0 and is not imported. Schutte et al., IJCAI 2024, https://www.ijcai.org/proceedings/2024/0538.pdf, report that empirical regret surrogates can overfit noisy scenarios and propose robust variants. M719 therefore shares future worlds across actions and treats roots as the independent units; this is a design motivation, not an assertion that their loss transfers.

## Frozen treatment

Use the exact 33-feature vectors, 12-action candidate support, and 24-world development target means already frozen in `M-714_development_results.json`, whose status is COMPLETE and whose provenance is bound to the M714 implementation/cohort freezes. Only the 40 M714 development roots may be read for training. M714 heldout cohort/results/analysis and all M716-M718 outputs are forbidden training inputs. The M714 development values are labels, not independent evidence for M719 performance.

For each development root, construct every unordered action pair `(i,j)`. Let `d = target_mean[i] - target_mean[j]`, and soft preference `p = sigmoid(d / 2.0)` (temperature fixed at 2.0 score points). Standardize action feature columns using only the 480 M714 development action rows, then form pairwise feature differences. Fit one deterministic L2-regularized logistic model, penalty `10.0`, with each root's pair weights summing to exactly one. Use full-batch deterministic optimization, fixed iteration/tolerance, and canonical pair order. At inference, rank by linear score; original candidate index breaks ties. No feature selection, temperature sweep, or regularization tuning.

Controls are: (1) static equity on the identical 12-action support; (2) the frozen M714 development ridge model, with no refit or recalibration. These are decision-value controls only.

## Fresh cohort and heldout reference

Create one fresh NWL23 RandomAgent-vs-GreedyAgent root per source game, alternating seats/generator profile by seed parity. Eligibility matches M714: turn 8-40; bag 1-80; acting rack size 7; opponent rack nonempty; 12-40 legal plays; valid public unseen multiset. Select the first eligible root by public state only. Use local frame **7190201-7190500**, quota **20 roots**, no replacements or extension. This frame is not reserved until code, Tier 1, runtime probe, and all source/native inputs are frozen.

For every heldout root, evaluate all 12 frozen-support actions on 128 disjoint shared hidden-rack worlds using `native_diagnostic_depth2_trial_value` and the frozen legal-state transition. Exactly 1,536 native calls/root. The same physical rack and evaluator seed are paired across actions. The independent reference is the best mean among the 12 supported actions; this is not a full-legal-move oracle. M714 development world IDs, M714 heldout data, M716/M717 streams, and M718 fixture 7180001 are excluded. Do not expose heldout target means to the trainer or selector.

## Tier 1, runtime, and integrity gates

Before seed reservation, tests must establish: deterministic feature scaling and pair enumeration; exact root-total pair weights; pairwise translation invariance under a constant target shift per root; equality of pair probabilities to the stated logistic formula; synthetic recovery of a known ranking; deterministic tie behavior; no mutation or leakage from forbidden M714 files; exact 12-action Python/native support parity; and fixed-world call repeatability/board immutability.

Run a separate seed-free per-root feasibility probe on a deterministic eligible fixture outside the source frame. The hard cap is **180 seconds/root** and **512MiB peak RSS**. If the fixture is ineligible, the probe times out, or any gate fails, stop and retire that fixture; do not replace it or widen limits. Freeze source, environment, lexicon, loaded native binary, M714 training-input hashes, and model artifacts before reserving the fresh frame.

The one-shot collector must complete quota with at most 300 complete source games. Evaluation requires 20/20 eligible roots, exact 1,536 calls/root, valid physical draws, finite values, unique/disjoint RNG IDs, unchanged board/state, and <=180 seconds/root. Any hard failure retires the frame; no heldout rerun or replacement. The bootstrap resamples roots (not action pairs) with 10,000 replicates, seed 7190001.

## Metrics and decisions

Primary outcome is pairwise-ranker minus static-equity simple regret per root. Secondary is pairwise-ranker minus frozen-M714-ridge regret. Report means, medians, root-cluster 95% percentile intervals, oracle-match rates, and runtime. Advancement requires all integrity gates, mean primary delta **<= -1.0 point/root**, primary 95% CI upper endpoint **< 0**, and secondary CI upper endpoint **<= 0**. Evidence against the primary hypothesis requires primary 95% CI lower endpoint **> 0**. Otherwise the result is inconclusive. The support-limited outcome is not general strength evidence.

No heldout tuning, criterion changes, production/default/champion updates, EX-182 work, Macondo strength claims, or ladder promotion are authorized. Any competitive evaluation requires fresh seeds and the established Macondo ladder/promotion court.
