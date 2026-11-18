# M718 post-disposition three-family slate

**Date:** 2026-11-17. Search structure and endgame solving streak=1 after M718. Tier 1 supported delayed resolution on a tiny exact game; the fixed Scrabble feasibility probe timed out at its unchanged 6s cap before producing diagnostics. Do not rerun fixture 7180001, increase its cap, or use M716/M717 outcomes for tuning.

## Independent investigations

### First-principles theorist

For selecting among a legal root support, only within-position action order matters; absolute action-value calibration is unnecessary. M714's value regressor predicted scalar returns, while M716 tested fixed interactions. A pairwise objective can remove root-specific offsets and directly optimize the ordering that determines the move.

### Adversarial critic

Pairwise labels are correlated and can overcount many nearly identical action pairs. A pairwise model can also learn obvious score/equity ordering while missing rare tactical reversals. It must use one normalized contribution per root or pair weights summing to one per root, and compete on fresh roots against both frozen M714 regression and static equity. A positive development fit is not evidence; only fresh independent reference regret can adjudicate.

### Cross-domain researcher

Mandi et al. frame predict-then-optimize as learning to rank feasible solutions and derive pointwise, pairwise, and listwise losses. Their experiments concern combinatorial optimization benchmarks, not hidden-information games. The smallest transferable mechanism is a pairwise logistic ranking loss over action-feature differences, trained from M714 development counterfactual means; no paper code or external weights are needed. Schutte et al. further warn that empirical regret can overfit noisy scenarios, supporting common-world action labels and root-level heldout uncertainty rather than treating all pair rows as independent.

### Algorithm inventor

Candidate A is a root-normalized pairwise logistic action ranker: fit on frozen M714 development action means using pairwise differences, weight pairs within each root to total one, and compare its fresh-root regret against the unchanged M714 ridge model and static equity. This tests whether direct preference learning recovers strategic order despite imperfect scalar calibration.

### Experimental scientist

Use a fresh, disjoint local Random-vs-Greedy cohort and common reference worlds across all actions. Root is the statistical unit. Freeze features, pair construction, regularization, model, action support, and bootstrap before evaluation. A fixed 12-action support keeps the conclusion explicitly conditional on support; a heldout CI crossing zero is inconclusive.

### Performance engineer

Pairwise fitting is cheap relative to native reference calls. The dominant cost is the 128-world/action reference. Run a seed-free runtime probe against the registered per-root cap before reserving a new frame. The M718 timeout cautions against combining fixture discovery and expensive native work under one undiagnosed cap.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Information value, upside, cost, uncertainty |
|---|---|---|---|
| **A. Root-normalized pairwise action ranking** | Evaluation, utility, learned value or policy models | A pairwise ranker trained only on M714 development outcomes has lower fresh-root fixed-support regret than frozen M714 ridge and static equity. | High information value after scalar-value models did not advance; meaningful upside because move choice depends on order; moderate model cost, high native-label cost; uncertainty remains high. |
| **B. Equity-anchored quality-diversity move support** | Root candidate generation and action support | A small equity backbone plus descriptor-cell elites places better diagnostic actions in the same fixed-width support than equity-only ranking on fresh broad-bag roots. | High potential to expose moves excluded by top-score filters; M669 QD result was endgame-specific and did not beat its GP control; moderate implementation and reference cost. |
| **C. Response-conditioned opponent-rack posterior** | Belief state, rack inference, hidden-information modeling | Conditioning exact/particle rack support on observed response class improves fresh heldout rack-composition calibration over the current profile mixture. | Strong strategic relevance; prior action-conditioned work has substantial runtime and collection risks; high implementation cost and uncertainty. |

## Selection

Select **Candidate A as M719**, primary family **Evaluation, utility, and learned value or policy models** (streak 1). The PMLR paper gives a concrete, compact transferable ranking mechanism; its core claim can be tested without changing root support or evaluator labels. M714 development labels may be used for training only, as they were explicitly development data; M714 heldout values, M716/M717 outcomes, and M718 fixture data remain excluded. M719 is diagnostic only and cannot promote a production policy.

## External source notes

- Jayanta Mandi, Víctor Bucarey, Maxime Mulamba Ke Tchomba, and Tias Guns, “Decision-Focused Learning: Through the Lens of Learning to Rank,” ICML 2022, PMLR 162, pp. 14935–14947. Mechanism: pointwise/pairwise/listwise differentiable ranking losses over a subset of feasible solutions; subset size controls runtime. Original domain: predict-then-optimize on combinatorial optimization benchmarks. Transfer: pairwise action ranking on fixed Scrabble candidate supports. Source: https://proceedings.mlr.press/v162/mandi22a.html. No code copied; official code repository is GPL-3.0, so it is not imported.
- Noah Schutte, Krzysztof Postek, and Neil Yorke-Smith, “Robust Losses for Decision-Focused Learning,” IJCAI 2024. Mechanism: robust alternatives to empirical regret loss, motivated by empirical-sample overfit and uncertainty; evaluated on optimization tasks. Transfer: keep root as inferential unit and validate against independent shared worlds. Source: https://www.ijcai.org/proceedings/2024/0538.pdf. No code copied.
