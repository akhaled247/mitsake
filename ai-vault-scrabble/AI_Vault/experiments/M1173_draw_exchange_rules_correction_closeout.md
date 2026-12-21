# M1173 closeout: corrected draw-before-return exchange screen

**NO ADVANCE.** The initial M1128 exchange screen returned exchanged tiles before drawing replacements. Mitsake's `Game._exchange` draws from the old bag first, then returns and shuffles the exchanged tiles. M1128's utility result is rule-invalid and carries no inference. This follow-up was preregistered with the original M1128 decision gates unchanged.

M1173 verified the exact 12 frozen M1128 view/action hashes, then evaluated fresh diagnostic worlds keyed with M1173. It used draw-before-return semantics for exchanges. Discovery selected exchange in **2/12** views, both early (0 middle, 0 late). Held-out mean paired utility delta was **-1.093 points/view**, with a two-level bootstrap 95% interval **[-3.587, +0.662]**. The gates failed: fewer than three selected views, mean below +2, lower interval bound below zero, and no selected exchange in middle or late strata. Do not implement this candidate from these results.

All **384** held-out paired worlds were retained. Independent audit confirmed the exact M1128 frozen fixture identity, 32 worlds per view, every stored delta as exchange minus baseline, the overall mean, and the preregistered two-level bootstrap interval. Runner inventory checks passed for every simulated action/world. Runtime was **31.08 seconds**. This is an archived-position max-score rollout proxy, not a strength estimate. No engine source/defaults, games, or match seeds changed.

An earlier run in this turn used the colliding M1129 ID before the repository check found that M1129 was already assigned to a bingo-opportunity study. Its outputs are preserved as `M1173_id_collision_superseded_*` and are not part of M1173's evidence; the authoritative fixture and results were regenerated under M1173.

Artifacts: `M1173_draw_exchange_rules_correction_preregistration.md`, `M1173_draw_exchange_rules_correction_screen.py`, `M1173_frozen_fixtures.json`, and `M1173_draw_exchange_rules_correction_results.json`.
