# M1163: hindsight opponent-rack root sensitivity

**Status:** COMPLETE / DECISION-RELEVANCE SIGNAL / NO POLICY INFERENCE.

The public cohort and 16 public rack samples were frozen before the Quackle racks were read. It contained 634 legal Mitsake plays with bag >=20 across 40 independent M1126 seed clusters, followed by a Quackle decision-start; 392 were early and 242 middle. For the six-root KLV2 set (recorded action substituted for the sixth root when absent), the root maximizing public mean and the root maximizing `root score + KLV2 leave - max opponent score` on Quackle's retrospectively revealed rack differed on 38.5% of decisions (cluster bootstrap 95% CI 34.8%–42.3%). Restricted-set oracle regret averaged 3.05 points (95% CI 2.51–3.64); on losses it was 3.61, on wins 2.63. This establishes sensitivity of the proxy ranking to the hidden rack, not causal game value or attainable strength.

The opponent-policy proxy has a clear limitation: Quackle's recorded reply attained the maximum legal score on only 204/620 play replies (32.9%). This rate was 43.2% in losses and 24.9% in wins. `max_score` therefore does not describe Quackle's actual reply on most turns, and the hindsight regret cannot be treated as recoverable competitive points. The result supports investigating a reply-policy-aware opponent model, but existing `max_equity` and phase-softmax routes failed root-action transfer; do not retune them.

No hidden rack entered a public candidate, root set, or world sample; exact racks were used only after cohort/root/public worlds were frozen. No engine source, defaults, matches, or official seeds changed. Artifacts: preregistration, `M1163_frozen_public_cohort.json`, runner, progress, and results JSON.
