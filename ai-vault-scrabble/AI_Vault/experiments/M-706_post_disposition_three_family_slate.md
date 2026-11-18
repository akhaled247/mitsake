# M706 post-disposition three-family research slate

**Date:** 2026-11-17. M706 stopped before external collection. Its reply-policy strength hypothesis remains untested because the local diagnostic exceeded the literal 1,200ms whole-decision gate in 41.25% of calls, including 35% of current max-score controls; Tier 1 also completed after Tier 2, so the runtime result is exploratory only. The M706 seed proposal is unused. Consecutive substantive families: M705 Belief, M706 Opponent action/reply; current family streak is Opponent=1.

## Independent investigations

### First-principles and adversarial views

An action-likelihood model is a latent choice of opponent-policy parameters. M704's point map can be a poor plug-in estimate for a downstream rack posterior: M705 showed HASTY harm, SIMMING benefit, and a uniform-reference miss. The adversarial alternative is that the model is simply overconfident or misspecified, so averaging cannot help; any new candidate must be scored on fresh games and retain uniform and selected-map controls. M706 separately found that the nominal rollout cap is not a hard whole-decision wall, so no strength comparison using that budget is valid until a new protocol defines actual measured compute.

### Cross-domain transfer and sources

Madigan & Raftery describe Bayesian model averaging as averaging predictions over candidate models with posterior model weights, propagating model-selection uncertainty rather than treating one selected model as certain. Raftery et al. report improved predictive performance from model averaging in regression settings; this is not evidence of Scrabble transfer. Richards & Amir apply action likelihoods to hidden-rack inference in Scrabble, while Southey et al. explicitly separate uncertainty about hidden state from uncertainty about opponent strategy in poker. M707 translates only the model-uncertainty mechanism: use M704's frozen development action scores to form fixed, equal-game exponential weights over its 25 temperature maps per profile, then mix `P(observed play | rack, map)` before the rack posterior update. Treat the weights as a declared score-weighted ensemble, not a calibrated full Bayesian posterior, because M704's equal-game fit score is not a generative marginal likelihood.

- Madigan & Raftery, *Model Selection and Accounting for Model Uncertainty in Graphical Models Using Occam's Window*, JASA 1994: https://sites.stat.washington.edu/raftery/Research/PDF/madigan1994.pdf
- Raftery, Madigan & Hoeting, *Bayesian Model Averaging for Linear Regression Models*, JASA 1997: https://sites.stat.washington.edu/raftery/Research/PDF/rmh1997.pdf
- Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007: https://ijcai.org/proceedings/2007/239
- Southey et al., *Bayes' Bluff: Opponent Modelling in Poker*, UAI 2005: https://webdocs.cs.ualberta.ca/~bowling/papers/05uai.pdf

## Candidate slate

| Candidate | Primary family | Mechanism and prediction | Evidence, information value, cost, uncertainty |
|---|---|---|---|
| **A. Score-weighted model averaging in rack posterior** | Belief state, rack inference, hidden information | Replace M704's single profile temperature pair with a fixed mixture over its 25 development-scored maps. Treatment-minus-MAP rack Brier is predicted to improve, especially where the dev score distribution is diffuse. | Directly addresses M705's HASTY/SIMMING heterogeneity and plug-in uncertainty. M704 dev distributions have effective model counts ~2.34 HASTY and ~4.49 SIMMING under `exp(20 * equal-game score)`, enough to make a real distributional change. M697's shared multi-temperature native kernel may keep the update feasible, but 25-map joint history handling is uncertain. Fresh labeled game collection is moderate cost; no M705 label reuse. |
| **B. Approximate public-information search with shared action statistics** | Search structure and endgame solving | Sample hidden worlds but merge nodes by public observation, using rollout values rather than the exact all-action oracle. Predict reduced information-set regret at matched wall. | M675 found a narrow five-root clairvoyance gap; M681/M698/M699 exact value protocols failed runtime and M683 lacked eligible support. High upside, but a fully approximate baseline/oracle design is substantial and previous feasibility risk is high. |
| **C. Root compute allocation using measured per-action work** | Compute allocation, sampling, and metareasoning | Allocate candidate trials by measured marginal runtime and value uncertainty; predict improved regret per second versus uniform calls. | M701 found action-cost rank persistence only 0.25 (exploratory); M674 and M691 tested allocators failed their regret gates. M706's 80-call runtime diagnostic again shows fixed rollout calls do not imply a hard whole-decision clock. High diagnostic value, but strategic value is uncertain and prior allocator families should not be repeated unchanged. |

## Selection

Select **A: M707, score-weighted model averaging for rack inference**. It tests a different probability representation, rather than retuning M705's selected maps, and uses only the already frozen M704 development scores to define weights. Fresh NWL23 games and labels are required. Before implementation, preregister the exact weight equation, prior/map set, posterior likelihood mixture, uniform/MAP controls, runtime gate, phase support, and scorer. No M705 labels, predictions, outcomes, or seed data may be reused. The prediction result will not imply move strength; any competitive test needs a separate preregistration and a valid end-to-end compute budget.
