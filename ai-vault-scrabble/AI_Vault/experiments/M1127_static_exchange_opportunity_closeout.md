# M1127 closeout: static exchange override activation

**CLOSED / DESCRIPTIVE ONLY / NO ENGINE CHANGE.** This retrospective diagnostic applied the existing `_exchange_if_strictly_better` helper to M1126 public decision states; it ran no games, used no new seeds and made no strength claim.

Across the two Mitsake arms, the helper would replace **23 of 1,525** eligible recorded plays with an exchange (1.51%): 9/760 control and 14/765 depth 2. The M1126 agents did not enable this option, so their 7 recorded exchanges were forced/fallback cases.

Quackle made **63** exchanges in the 160 games; **59** occurred with bag size at least 7. On Quackle's own rack at those 59 exchange states, the existing helper, compared against Mitsake's best equity play on that view, would choose an exchange in **21** contexts and match the opponent's exchange count in **9**. This is a counterfactual policy proxy, not evidence that the helper predicts Quackle or improves play.

The new external traces establish real exchange exposure, unlike the earlier M1028 fixture set with 0/12 exchange transitions. They do not validate the old static leave-only rule. The next useful candidate is a draw-aware exchange action value that samples replacement racks and accounts for the opponent turn before our next play; test its activation and decision quality on frozen public views before using fresh match seeds. Do not reopen the failed bingo-quiescence extension.

Cross-domain lead: [Sequential Inverse Plan Search (NeurIPS 2020)](https://proceedings.neurips.cc/paper/2020/hash/df3aebc649f9e3b674eeb790a4da224e-Abstract.html) treats observed actions as evidence about hidden goals under boundedly rational planning. A Scrabble analogue could use the public exchange count as a likelihood over opponent rack/policy particles; this is a separate hypothesis and has not been validated here.

Artifacts: `M1127_static_exchange_opportunity_results.json`, `M1127_static_exchange_opportunity_expanded_results.json`, script `M1127_static_exchange_opportunity_diagnostic.py`; source traces and integrity are M1126 artifacts.
