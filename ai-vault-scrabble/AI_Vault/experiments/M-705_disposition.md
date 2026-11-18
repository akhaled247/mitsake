# M705 disposition: profile-conditioned rack posterior did not advance

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1 after M704 Data). **Disposition:** frozen advancement gate failed; overall result inconclusive under the registered evidence-against rule.

## Frozen result

The one-shot collection completed all 40 terminal games per profile under the 7,200-second total cap. Public replay, tile/rack checks, alternating seats, profile identity, and label-blind selection passed. The prediction freeze includes 125 states: HASTY 58 (39 high-bag, 19 low-bag) and SIMMING 67 (40 high-bag, 27 low-bag), meeting the preregistered distinct-game and phase support floors. No rack labels entered selection or prediction.

Primary treatment-minus-shared rack-composition Brier was **-0.0000127864**, stratified 20,000-replicate game-cluster bootstrap 95% CI **[-0.0000533556,+0.0000267773]**. The frozen advancement requirement (upper endpoint below -0.00001) failed. Because the upper endpoint is positive, the preregistered evidence-against condition (upper endpoint <=0) also did not hold. Classify the overall result as **inconclusive**, with the advancement gate failed.

The profile results diverged:

- **HASTY:** treatment-minus-shared **+0.0000361110**; profile interval [-0.0000160227,+0.0000925096]. This is a small point-estimate harm, but within the +0.00010 profile harm guard. Treatment was +0.0001037544 versus uniform, just outside the preregistered +0.00010 uniform guard.
- **SIMMING:** treatment-minus-shared **-0.0000616838**; profile interval [-0.0001243606,-0.0000068650]. This profile-specific predictive improvement is statistically separated from zero, but does not override the failed equal-profile primary gate. Treatment was +0.0001464198 worse than uniform, also outside the uniform guard.

The equal-profile treatment mean was +0.0001250871 worse than the public unseen-tile uniform-composition baseline, missing the overall uniform guard. Within-cap fractions passed: HASTY 0.9253 (12/174 fallbacks), SIMMING 0.8408 (29/201 fallbacks). Fallbacks remained scored as preregistered.

## Scientific interpretation

M704's profile-specific action maps improved held-out action log likelihood, driven mainly by HASTY. Applying those maps inside the rack posterior did **not** transfer uniformly: HASTY's rack Brier worsened while SIMMING's improved. Better prediction of the opponent's chosen action does not by itself guarantee a better posterior over the opponent's rack composition; the downstream prior, refill model, particle approximation, and composition score also matter. The uniform-reference guard makes this a meaningful warning about the tested posterior package, despite the inconclusive primary interval.

This does not establish that the M704 action maps are wrong, that all profile-conditioned beliefs fail, or that move selection/playing strength changes. Do not refit or retune on M705 labels, selectively deploy the SIMMING result, or claim an engine improvement. Any decision-value experiment must use a new preregistration and fresh match seeds.

## Integrity, artifacts, and seed disposition

Collection and prediction integrity passed: HASTY 40 games / 921 turns / 915 legal rows / 458 rack-label checks; SIMMING 40 / 1,032 / 988 / 521. Each profile had 20/20 seat balance and 0 rack leaks. Frozen phase support met minima. Collection took 1,920.43 seconds. Prediction freeze SHA-256: `47953a000b161891488b372d13b9469f5f544e6df257b3d5a32dcbf870bf2df5`; scored analysis: `M-705_confirmation_analysis.json`; source/runtime freeze SHA-256: `3df11868e28158e6acc34b6caaf34ee395efcfd5b1ad525c11e7fd4f515b7660`.

Preserve all earlier M705 fixture, implementation, and freeze failures and amendments. Retire HASTY seeds 20296538-20296577 and SIMMING seeds 20296578-20296617. No replacements, label reuse for tuning, production/default/champion change, EX-182 change, or strength claim. Next unused Macondo seed: **20296618**.

## Next research route

The required post-disposition slate compares three distinct families. M705 gives a direct reason to test the M704 action model at the decision stage as a reply policy, independently of its failed transfer into rack-composition prediction. The selected next hypothesis is M706 in **Opponent action or reply policy**: sample depth-2 opponent replies from frozen, known-profile action likelihood maps and test competitive value under matched decision clocks against current max-score replies and a shared-map softmax control. This is a new downstream mechanism test, not a refit of M705. See `M-705_post_disposition_three_family_slate.md`.
