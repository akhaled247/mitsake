# M1176 closeout: first-turn score opportunity cost

**No first-turn score-selection deficit found in the M1126 depth-2 arm.** Across 44 Mitsake-win and 36 Mitsake-loss first turns, chosen moves gave up a mean **2.91** and **2.58** immediate points, respectively, versus the highest legal play score. Win-minus-loss score-regret difference was **+0.33 points** (40-cluster bootstrap 95% CI **[-1.71,+2.38]**). The first-turn move tied the maximum score in **59.1%** of wins and **61.1%** of losses (difference **−2.0 points**, CI **[-24.1,+21.3]**). Both intervals cross zero; this diagnostic gives no evidence for changing the opening score policy.

Maximum legal scores were markedly lower in losses (**28.1**) than wins (**38.8**); chosen scores were **25.5** vs **35.9**. This aligns with M1175's first-rack difference and indicates that low first-turn scoring opportunity, rather than extra immediate score surrendered by the depth-2 policy, accounts for much of the observed raw score gap in these outcome-conditioned records. It remains retrospective and cannot separate rack luck from other game conditions or estimate a controllable strength gain.

Control-arm first-turn regret was 1.49 in wins vs 3.51 in losses (difference −2.03, CI **[-3.53,-0.66]**), but the separate historical arm/outcome association is not a causal candidate comparison. No source/default/seed changed.

The runner hit an integrity edge case in one initial invocation: an opening rack had no legal play. Before any outcome aggregate was produced, the contract was amended to record zero maximum score/regret for no-play states and to exclude pass/exchange from max-score ties. The final pass covered all 160 games. Results preserve one public first-turn row per game, exact legal-play count, chosen score, max score, and score gap.

Artifacts: `M1176_first_turn_score_opportunity_preregistration.md`, `M1176_first_turn_score_opportunity_diagnostic.py`, and `M1176_first_turn_score_opportunity_results.json`.
