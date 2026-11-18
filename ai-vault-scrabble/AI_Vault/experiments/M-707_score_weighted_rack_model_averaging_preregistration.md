# M707 preregistration: score-weighted temperature model averaging in rack inference

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1 after M706 Opponent). **Secondary family:** Data/opponent characterization. **Class:** fresh rack-composition prediction; no decision-value or strength claim.

## Hypothesis

M705 used only the single best M704 profile temperature pair inside `update_rack_posterior`. The overall rack-Brier gate was inconclusive, the uniform-reference guard failed, and profile effects had opposite signs. M704's 25-map development score distributions retain uncertainty that a single selected map discards. A score-weighted mixture of those frozen action models may give better rack-composition Brier than the M704 maximum-score map by reducing plug-in overconfidence.

This is a fresh test of a changed probability representation, not a refit. M704 development artifacts alone define the candidate temperature set and fixed weights. M704 confirmation outcomes and all M705 labels, predictions, and outcomes are excluded from any weight calculation, implementation tuning, selection, or scoring. No weights are learned from M707 games.

## Frozen model and mixture equation

For profile `p`, M704 supplies 25 two-phase maps `m=(T_high,T_low)` from grid `{2,3,4,6,8}^2`, equal-game log-score `ell[p,m]`, and 20 development games. Define fixed score weights:

`w[p,m] = exp(20 * (ell[p,m] - max_j ell[p,j])) / sum_j exp(20 * (ell[p,j] - max_j ell[p,j]))`.

These are equal-game score-weighted ensemble weights, not a calibrated Bayesian model posterior: the M704 score is a predictive fit statistic, not a generative marginal likelihood. For one observed play in phase `q`, marginalize the map's other phase and compute:

`L_mix(rack) = sum_m w[p,m] * softmax_equity_probability(observed_play | rack, T[m,q])`.

The complete action probability is averaged before multiplying by the physical unseen-tile prior and the existing refill model. Do not average temperatures or log-likelihoods. Use the exact M704 frozen development scores and map order; no rounding of weights. A native shared-super-rack multi-temperature pass may compute all five phase probabilities for the same rack batch, after exact per-rack/action parity is established.

Controls: the M704 selected MAP pair (HASTY T2/T2, SIMMING T6/T6), shared T4/T4, and the existing deployed phase schedule (T6 when both registered bag conditions hold, otherwise T3). Uniform unseen-tile composition is a frozen harm-reference. Use identical public transitions, proposal seeds, 64 particles, batch 64, 500ms update cap, and leave coefficient 1.0 across model arms. All fallbacks remain scored as uniform per the M705 contract.

## Fresh data and label boundary

Collect 40 complete NWL23 Macondo v0.13.9 games/profile, alternating Mitsake seat 20/20:

- HASTY: **20296618-20296657**
- SIMMING: **20296658-20296697**

Each seed is used once, no replacement. These ranges are unreserved pending Tier1, runtime, and source/runtime freeze. Full-game one-shot collection cap: 7,200 seconds total. Any nonterminal, timeout, helper/version/seed mismatch, replay failure, seat imbalance, rack leak, or tile invariant failure retires the complete launched block. M706's proposed frame was never invoked and is not an M707 input.

Select at most the first eligible public state per game and phase using the frozen M638/M705 selector, with >=5 prior search-seat plays, preceding Macondo play using 1-6 tiles, and nonempty bag. Require >=30 distinct games/profile overall and >=8 distinct games/phase/profile. Freeze selected public states and all paired predictions before opening actual rack labels. No hidden rack or post-action outcome may reach selection, proposals, mixture weights, or predictor calls.

## Tiered procedure

**Tier 1 correctness:** verify 25 weights/profile are finite, nonnegative, normalized, and deterministic; phase marginals normalize; exact mixture weights match a direct 25-map reference; native shared-super-rack multi-temperature results match independent single-temperature calls within 1e-12 on legal duplicate/blank fixtures; physical rack prior and tile/refill invariants match the existing independent oracle; native/Python parity and profile/phase selection pass. Preserve any initial failures and retries.

**Tier 2 runtime:** use 20 fresh local legal transitions, not M705 positions. Compare 64-particle MAP and mixture updates under the frozen 500ms budget. Require >=75% mixture updates complete under 500ms, all outputs normalize and preserve public tile counts, and max fallback fraction <=25%. Stop without Macondo seeds if any condition fails. This M707 budget is measured on the rack update itself; do not mislabel the separate SearchAgent `rollout_depth_ms_cap` as a whole-decision wall clock (M706's local diagnostic showed that distinction).

After Tier2, freeze source, M704 score artifact, native extension, lexicon, interpreter, Macondo helper, collector, predictor, seed frames, and scoring code. Then reserve and validate the two fresh Macondo blocks before collection.

## Outcomes and gates

Primary endpoint: mixture-minus-MAP 27-type rack-composition Brier, per-game state averaging, then equal-game within profile and equal weighting across profiles. Paired game-cluster bootstrap, 20,000 replicates, PCG64 seed **70720261117**. Report each profile and high/low phase, plus secondary contrasts to shared T4/T4, existing phase schedule, and uniform baseline; include within-cap fraction, fallbacks, particle ESS, and state support.

Advancement requires complete integrity/support; primary 95% bootstrap **upper endpoint below -0.00001**; each profile point estimate no worse than +0.00010; equal-profile mixture mean no worse than uniform by more than +0.00010; and >=75% within-cap calls/profile. An upper endpoint <=0 with integrity/support passing is evidence against the tested score-weighted mixture. Other gate misses are inconclusive/infeasible. No repeated looks, weight changes, seed replacement, or label-driven follow-up tuning. Passing is rack prediction only; any move-strength experiment needs a separate fresh preregistration.

## External transfer and provenance

Madigan & Raftery (1994) and Raftery et al. (1997) motivate averaging predictive distributions over model uncertainty rather than treating one selected model as certain; their empirical setting is graphical/linear regression and does not establish Scrabble benefit. Richards & Amir (2007) motivate action-likelihood rack inference in Scrabble; Southey et al. (2005) distinguish hidden-state and opponent-policy uncertainty in poker. M707 adapts only fixed weighted averaging of likelihoods. No third-party code is copied.

- Madigan & Raftery (1994): https://sites.stat.washington.edu/raftery/Research/PDF/madigan1994.pdf
- Raftery, Madigan & Hoeting (1997): https://sites.stat.washington.edu/raftery/Research/PDF/rmh1997.pdf
- Richards & Amir (2007): https://ijcai.org/proceedings/2007/239
- Southey et al. (2005): https://webdocs.cs.ualberta.ca/~bowling/papers/05uai.pdf

No production/default/champion/EX-182 change. No M707 data have been collected and no Macondo seeds are reserved.
