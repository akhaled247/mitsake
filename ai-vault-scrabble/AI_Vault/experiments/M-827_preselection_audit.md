# M827 preselection audit and diverse candidate slate

**Date:** 2026-11-22. No new outcomes or seeds were examined to select this slate.

## Route correction

The M826 checkpoint initially pointed M827 toward an anytime spread-utility best-arm rule. Archive inspection falsified the novelty claim: M790's paired Hoeffding mixture and M791's predictable empirical-Bernstein confidence sequence both passed synthetic safety checks but saved only 0.87% and 0.28% evaluations, respectively, and both failed their frozen 15% practical gate. The integration-gap matrix explicitly closes confidence stopping from the immediate queue. Do not preregister or repeat that route.

The cross-domain MAP-Elites position-discovery transfer is also not selected: M621 exhausted its exact-oracle budget, M738's cohort collector failed its frozen quota, M740's fixture yielded no eligible root, and M669 already compared QD with single-objective GP on held-out exact endgame action values without a QD-over-GP advantage. M730's full-phase symbolic search stopped before value collection due to fixture scarcity; it remains untested, not negative, but an unchanged reprise would repeat its fragile fixture premise.

## Three-family slate

| Primary family | Candidate mechanism | Evidence, impact, cost, and uncertainty |
|---|---|---|
| **Compute allocation, sampling, and metareasoning** | Cross-fitted multivariate control variates on common hidden-rack scenarios. Estimate action-specific coefficients on one independent scenario fold and apply them on the other, reversing folds; controls have exact hypergeometric means. | EX-271's fixed coefficient on rack face points increased per-candidate variance by 3.23% and treatment compute by 18.9%; it did not exploit common-world action contrasts or fit coefficients independently of the evaluation fold. A new paired multivariate estimator could reduce fixed-budget move-ranking error without changing the utility or stopping rule. Moderate implementation cost; benefit is uncertain because rack-composition controls may explain little residual variance and cross-fitting spends samples estimating coefficients. Cheap synthetic falsification is available before native integration. |
| **Belief state, rack inference, and hidden-information modeling** | A set-valued opponent-rack posterior that preserves racks compatible across several plausible action policies, then selects by worst-case regret over that posterior envelope. | Bayesian/RangeFinder variants have unstable or costly evidence (M539-M553, M402, M528, M629, M650, M705, M727, M783); M673's reply-model minimax regret was inconclusive and M695 missed feasibility. A policy-robust rack support is a substantial representation change, but exact support and runtime are high-risk. |
| **Evaluation, utility, and learned value or policy models** | Full-phase action-value program evolution with deterministic handcrafted legal fixtures and a held-out game-group archive. | M669 QD improved over static equity on exact endgames but not over scalar GP; M730's corresponding full-phase mechanism never reached labels because only 2/5 fixture roots qualified. Higher potential transfer to ordinary play, but fixture and label construction are expensive and overfit risk is high. |

**Selection:** choose the cross-fitted control-variate mechanism for a bounded, synthetic first falsification. It is different from M790/M791 (fixed-budget estimator precision, not stopping/elimination), from M741 (keyed coupling primitives were tested only at Tier 1 and its fixture was infeasible), and from EX-271 (one fixed coefficient, unpaired candidate samples). This small experiment cannot establish Scrabble strength; a pass only authorizes a fresh real-position estimator diagnostic. Primary-family streak: compute/sampling = 1 for this new substantive hypothesis; M826's primary family was evaluation/utility.

## Transfer sources and limits

- Lavenberg & Welch's control-variate work motivates coupling alternative systems with common random inputs; the operative Scrabble transfer is to compare candidate moves on the same rack/draw scenarios and model each candidate's residual response to known-mean rack features.
- Glynn & Szechtman, [Regression-based Methods for Using Control Variates in Monte Carlo Experiments](https://www.econstor.eu/bitstream/10419/189127/1/qed_wp_0803.pdf), derive regression adjustment using controls with known population means. Their paper concerns Monte Carlo estimation, not move selection or Scrabble strength.
- Cross-fitting separates coefficient estimation from the samples whose means are adjusted. It preserves unbiasedness conditional on the fitted coefficients when held-out scenarios are independent and each centered control has exact zero expectation. It does not guarantee variance reduction or better action choices.
- EX-271's archived result reports the fixed rack-point adjustment increased measured variance; that exact coefficient is retained only as an ablation and will not be retuned.

