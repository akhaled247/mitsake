# M725 preregistration: prequential Bayesian opponent-profile inference

**Date:** 2026-11-17. **Primary family:** Data, opponent characterization, empirical behavioral models (streak 1 after M724 Compute). **Class:** frozen-model heldout, rack-conditioned profile-identification diagnostic. No move-selection, strength, or promotion claim. See amendments 01-03 for support, fixture and information-set clarifications.

## Hypothesis

Within a game, updating the equal prior over the frozen M704 HASTY and SIMMING phase-action models from prior observed opponent actions improves prequential next-action log likelihood over a fixed equal mixture. The mechanism is public action-history evidence identifying which policy profile is generating moves.

## Frozen inputs and methods

- Use the M704 `M-704_selected_model_freeze.json` profile maps exactly as frozen: HASTY T2/T2 and SIMMING T6/T6. Verify its embedded hash and the linked M704 model freeze; do not refit temperatures or alter features.
- Extract legal action sets and the played action using the frozen M632/M704 scorer. As clarified in amendment 03, offline legal-action and equity reconstruction uses the Macondo actor's exact rack; no SearchAgent rack, unseen bag order, or game outcome enters the likelihood.
- At each eligible opponent turn, compute each profile model's action log likelihood under the observed legal set. The control is the fixed 50/50 log-mixture for that action. The treatment is the prequential mixture using posterior profile weights based only on earlier eligible opponent actions in that same game; reset to 50/50 at game start. Use a stable log-sum-exp update.
- Score only opponent turns 4 through 40 (inclusive) with bag size at least 10, legal-set size at least 12, and a replay-verified played action. Require at least 50 scored actions/game and 15 complete games/profile.

## Cohort and integrity

Collect 20 complete NWL23 Macondo v0.13.9 games per profile (`macondo-hasty`, `macondo-simming`), alternating seat, with fresh source seeds HASTY **20296718-20296737** and SIMMING **20296738-20296757**. Reserve only after pure helper Tier1, source/model freeze, and a fixture runtime probe pass. One-shot collection and scoring; no replacements or frame extension. Freeze turn streams before computing profile likelihoods. Verify game terminal status, replay legality, profile/version/lexicon identity, no SearchAgent rack leak, exact seed coverage, and source hashes.

## Primary metric and gates

For each game compute mean treatment-minus-control log likelihood (nats/action), weighting games equally. Primary is the mean of the two profile means, giving equal weight to HASTY and SIMMING. Use 10,000 profile-stratified game-cluster bootstrap replicates with seed 7250901.

- Advance the predictive mechanism only if the primary mean is at least +0.05 nats/action, its 95% interval lower endpoint is above 0, and neither profile mean is below -0.05 nats/action.
- Evidence against if the primary 95% interval upper endpoint is below 0.
- Otherwise classify as inconclusive. Report profile-specific estimates, action counts, posterior calibration and convergence, and the fixed-profile oracle only as descriptive context.

Any failed integrity, support, runtime, or cohort gate stops before profile-likelihood scoring. No repeated looks, temperature tuning, seed replacement, M704/M705 data reuse, competitive strength claim, production/default/champion change, or EX-182 change. If profile identification advances, preregister a separate public-information rack-marginalized, equal-compute playing-value test before integrating the posterior into search.
