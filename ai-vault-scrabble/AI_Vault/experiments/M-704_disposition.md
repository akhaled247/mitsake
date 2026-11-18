# M704 disposition: profile-conditioned phase action models

**Date:** 2026-11-17. **Primary family:** Data, opponent characterization, empirical behavioral models. **Disposition:** preregistered predictive advancement gate passed. **Scope:** action prediction only; no move decision or general-strength inference.

## Frozen question and result

M704 compared independent HASTY and SIMMING two-phase softmax temperatures with one equal-profile shared map, using fresh NWL23 Macondo v0.13.9 games and a pinned M632 legal-action scorer. Maps selected on development data were HASTY `(2,2)`, SIMMING `(6,6)`, against shared `(4,4)`; notation is `(bag_before >= 10, bag_before < 10)`. The maps were frozen before confirmation labels.

On the independent confirmation games, profile-specific minus shared equal-game action log likelihood was **+0.37708 nats/eligible play**, stratified 20,000-replicate game bootstrap 95% CI **[+0.28984,+0.46470]**. HASTY was **+0.71744** (profile CI [+0.64319,+0.78341]); SIMMING was **+0.03672** (profile CI [-0.11731,+0.19326]). Each profile point estimate exceeded the frozen -0.02 harm floor; the pooled threshold and lower-bound gates passed. Thus the pinned profile models predict choices better than the pooled fitted map on these two configurations. Simming's individual evidence is imprecise and must remain visible; the pooled gain is driven mostly by HASTY.

All four 20-game blocks completed: 40 development and 40 confirmation games, with 20/20 complete games/profile/stage and 10/10 first-player seat balance. Development had 228 HASTY and 227 SIMMING legal actions replayed; confirmation had 235 and 230. Rack leaks were zero in both stages. Phase support passed all floors. Each collector stage completed in about 1,012 / 1,005 seconds, under the frozen 3,600-second cap. The scorer checked Macondo version/lexicon, terminal status, seeds, telemetry rack boundary, replayed actions, and artifact hashes.

## Protocol deviations and implementation failures

1. The initial Tier1 wrapper expected six tests although its fixed command passed eight. Preserve the original FAIL artifact. Correction amendment 01 changed only the expected test count; retry1 passed 8/8 before any seeds were invoked.
2. After the first source/runtime freeze and seed reservation, the collector refused to launch because the freeze writer put seed frames under `profiles` while the collector required `stage_seeds`. The refusal occurred before creating a manifest or invoking a seed. Preserve the initial freeze as `M-704_implementation_freeze_initial_invalid.json` (SHA-256 `ca011800564afac9014af566b4e7d3e1934561cd7a1b1591fa94543c43dba419`) and correction amendment 02. A seed-free mapping test and retry2 (9/9) were added; the superseding freeze is SHA-256 `50fffff9b89164b9e562bf2ffa4302f93d8c60b6acd6cc24a96c79dfd7848b45`. Its collector accepted the exact registered frames. No seed was used by the refusal.
3. Both successful data stages were one-shot. No replacement seeds, refitting, or threshold changes occurred.

These are pre-data validation failures repaired without changing M704's model, cohort, metric, or gate. They do not qualify the predictive result; source and output hashes are retained in the freezes and manifests.

## Interpretation and archive

The result supports profile-specific behavioral likelihood heterogeneity for two pinned Macondo profiles. It does not show that profile-conditioned rack inference improves beliefs, that a move changes, or that Mitsake wins more games. Do not change production configuration or champion defaults. Retire development seeds 20296458-20296497 and confirmation seeds 20296498-20296537 after this disposition; no reuse.

External mechanism provenance: Richards and Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, combine a tile-count prior with `P(play | rack)` and use the posterior to bias simulated racks; their deterministic best-static-play likelihood is brittle and their evaluation used Quackle 0.91/TWL06. M704's frozen softmax model is a probabilistic alternative, not a reproduction of their engine or a strength comparison. Skat inference work by Schäfer et al., IJCAI 2009, identifies the brittleness of deterministic 0/1 action likelihoods and instead learns action-conditioned world-feature distributions; this motivates soft likelihoods but does not validate M704's Scrabble transfer. No external code was copied.

- IJCAI 2007 source: https://ijcai.org/proceedings/2007/239
- IJCAI 2009 source: https://ijcai.org/proceedings/2009/236
- Poker Bayesian opponent model: Southey et al., UAI 2005, https://webdocs.cs.ualberta.ca/~bowling/papers/05uai.pdf; its transferable point is separation of hidden-state and opponent-policy uncertainty, not direct Scrabble evidence.

## Next route

The post-disposition slate selects M705 in **Belief state, rack inference, and hidden-information modeling**: use the already frozen profile-conditioned softmax maps inside rack-posterior updates, then evaluate held-out rack-composition prediction on entirely fresh games. Compare against the shared M704 map and the existing phase schedule with matched particles, proposals, and inference cap. M704 confirmation labels remain closed to M705 scoring or tuning. A rack-prediction pass will still require a separate fresh decision-value/strength preregistration.
