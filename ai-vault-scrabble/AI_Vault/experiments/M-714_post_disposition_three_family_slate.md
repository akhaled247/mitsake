# M714 post-disposition three-family slate

**Date:** 2026-11-17. M714 Evaluation family streak=1 after M713 Compute. Its counterfactual depth-2 value model had +0.573 points/root more regret than static equity on heldout, 95% bootstrap CI [0,+1.291], so the result is inconclusive under both registered gates. Do not tune on M714 roots, values, model, or seed frames.

## Independent investigations

### First-principles theorist

M714 tested whether a compact mapping from public features to the depth-2 evaluator's action value can reproduce useful distinctions among a fixed top-12 set. It did not establish that action values are predictable on roots drawn from the engine's actual search policy. A separate issue is distribution shift: search-selected roots differ from Random-vs-Greedy roots, even when the candidate evaluator and move support remain identical. If the model is intended to guide Mitsake search, calibration on the intended state distribution is a prerequisite.

### Adversarial critic

The apparent model disadvantage could be noise from 20 roots, a poor feature map, or a development/heldout mismatch. It could also reflect a structural failure: ridge regression smooths action-value discontinuities and ranks from features that omit tactical word/cross-score structure. A new result must separate source-policy shift from model inadequacy. Do not use M714 outcomes to select a new feature set or regularization constant; freeze the old model and compare it with the static-equity control on an independently generated target-policy cohort.

### Cross-domain researcher

Off-policy evaluation and covariate-shift research distinguish conditional outcome structure from the distribution of contexts on which actions are selected. Here, the transferable mechanism is not an importance-weighted estimate: labels are directly recomputed for each legal action under common rack worlds. Instead, stratify roots by the policy generating their public states and test whether action rankings transfer from Random-vs-Greedy states to current SearchAgent states. The smallest test uses fresh SearchAgent roots, frozen M714 model weights, static equity, and the same independent fixed-world action-value reference. No inverse-propensity correction or external code is required.

### Algorithm inventor

Candidate **A**: a policy-shifted, frozen-model transfer diagnostic. Capture fresh legal decision roots from the current champion SearchAgent against a fixed diverse opponent rotation, then score the frozen M714 value model and static equity on the same 12 legal actions. The model cannot be refit. If it generalizes, the result supports later study of value-guided search; if it fails, paired diagnostics distinguish a broadly poor value map from shift-specific collapse.

Candidate **B**: public-observation information-set search with one shared action policy across hidden rack worlds, using a state-directed legal generator to solve M683's rare-state cohort problem. This is a structural Search-family test, with exact tiny-state parity before any cohort. High upside and high engineering/feasibility cost; M683's untested value claim remains open.

Candidate **C**: fixed-budget paired-difference best-action identification, using common rack worlds and sequential elimination only when paired confidence bounds separate actions. M713 supports common-world variance reduction but falsified the covariance-sign branch. M682's exact-oracle cohort was infeasible; a new version must first establish an inexpensive independent reference and must not retune M713's gate.

### Experimental scientist

Candidate A should compare model-minus-equity root regret on fresh SearchAgent-generated roots, with one source game per root, disjoint development and heldout seeds, 12-action support parity, common heldout worlds, and the same independent finite-reference oracle. The model and all criteria are frozen before heldout root collection. The test is diagnostic only; it cannot promote SearchAgent or claim match strength.

### Performance engineer

The SearchAgent collector can observe the acting public view without recording the opponent rack or ordered bag. Root generation and model scoring are cheap; native reference evaluation dominates. Probe the preregistered number of roots against the hard per-root and split caps before reservation. Do not integrate model inference into production clocks during this transfer test.

## Candidate slate

| Candidate | Primary family | Hypothesis and falsifier | Information value, upside, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Frozen M714 model transfer to SearchAgent roots** | Data, opponent characterization, or empirical behavioral models | The frozen M714 value model achieves lower regret than static equity on fresh SearchAgent roots. Falsified for the target distribution if its heldout CI supports harm; inconclusive if neither gate passes. | Directly tests whether the failure is tied to root-source shift; high relevance to deployment, moderate collection/reference cost, uncertain because M714 showed no within-distribution benefit. |
| **B. State-directed public-observation MCTS** | Search structure and endgame solving | Shared public-history action statistics improve finite-world root value over static equity while exact tiny-state parity holds. | Potential architecture-level gain; high upside, high implementation and oracle cost; M683 cohort rarity must be solved before values. |
| **C. Paired confidence-bound action racing** | Compute allocation, sampling, and metareasoning | Sequentially spend equal total calls on unresolved paired action differences and reduce heldout regret versus uniform paired allocation. | M713 gives positive CRN variance evidence; M682 exact-reference feasibility was poor. Moderate upside and cost, with high reference-quality risk. |

## Selection

Select **Candidate A as M715**, primary family **Data, opponent characterization, or empirical behavioral models** (streak 1 after M714 Evaluation). It targets a new root-source domain and freezes the already fitted model, so it does not retune M714 or reuse its evidence. The low observed M714 model performance lowers the prior probability of a positive result, but the experiment has high information value: it directly tests whether an intended-use distribution shift explains transfer failures before any search integration. Use fresh roots and fresh rack/evaluator streams; no M714 source-game seeds, roots, action outcomes, or confidence-interval endpoints may enter the new analysis. M715 remains a diagnostic, not a strength or promotion test.
