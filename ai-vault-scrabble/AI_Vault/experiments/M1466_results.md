# M1466 results - common-rack paired trial sampling screen vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 20 fresh clusters (40 games per arm).
Control W-D-L 17-0-23; candidate W-D-L 21-1-18.
Paired candidate-minus-control match points 0.1125 (95% cluster CI [-0.0625, 0.3000]); mean spread delta 21.700 ([-9.475, 52.525]).
Mean game-total SearchAgent time control/candidate 1005.8/838.0 ms; Macondo 17404.5/17809.4 ms.
Clock maxima/search-over-2000: control 1989.466ms/0, candidate 1086.417ms/0.
Action differences: {"different_game_move_sequences": 40, "first_divergence_actor_counts": {"macondo-zig-auto": 2, "search": 38}, "games_with_search_action_difference": 40, "identical_game_move_sequences": 0}.
Registered screen gate (delta MP >= +0.02 and spread delta > 0): True. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1466_summary.json`, preregistration, and source freeze.

## Result and disposition

**SCREEN PASSED / CONFIRMATION REQUIRED / NO ADOPTION OR DEFAULT CHANGE.**
Control W-D-L **17-0-23**; common-rack paired candidate W-D-L **21-1-18**.
Paired candidate-minus-control match points **+0.1125** (95% cluster bootstrap
CI **[-0.0625, +0.3000]**); mean paired spread delta **+21.700** (95% CI
**[-9.475, +52.525]**). The preregistered screen gate (both paired MP delta
>= +0.02 and mean spread delta > 0) passed; the confidence interval still
crosses zero, so this is screen-only evidence requiring the prospectively
specified fresh independent confirmation on 60 new clusters / 120 games per
arm.

Mean game-total SearchAgent decision wall was **1,005.8 ms control** vs
**838.0 ms candidate**; Macondo 17,404.5 vs 17,809.4 ms. Max SearchAgent
decision was **1,989.466 ms control** vs **1,086.417 ms candidate** (zero
>2,000/2,050/2,100 ms in either arm); Macondo max **2,023.733** vs **2,007.687
ms** (zero >2,050/2,100 ms). Both 40-game arms passed independent
outcome-excluding legality/deal/config (paired sampling false vs true, trials
4 both, legacy utility, max_score reply, KLV2, defaults) and clock audits;
source freeze verified. All 40/40 game move sequences differed; first
divergence actor Search 38 / Macondo 2.

Main seeds `20304106-20304125` are **CONSUMED**; smoke `20304126` is
**INVOKED_RETIRED** after both blind smoke audits passed. No retuning on these
seeds. The prospective confirmation route requires fresh seeds, both blind
audits, paired MP delta >= +0.03, 95% CI lower bound > 0, and mean spread
delta > 0; even a confirmation pass would still require the separate champion
adoption gate.
