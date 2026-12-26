# M1469 results - focused depth-2 top-3 x 8 screen vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 20 fresh clusters (40 games per arm).
Control W-D-L 16-1-23; candidate W-D-L 13-0-27.
Paired candidate-minus-control match points -0.0875 (95% cluster CI [-0.2500, 0.0750]); mean spread delta -18.850 ([-58.975, 18.675]).
Mean game-total SearchAgent time control/candidate 1333.7/3408.2 ms; Macondo 18403.5/17766.8 ms.
Clock maxima/search-over-2000: control 1671.273ms/0, candidate 1788.195ms/0.
Action differences: {"different_game_move_sequences": 38, "first_divergence_actor_counts": {"macondo-zig-auto": 4, "search": 34}, "games_with_search_action_difference": 38, "identical_game_move_sequences": 2}.
Registered screen gate (delta MP >= +0.02 and spread delta > 0): False. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1469_summary.json`, preregistration, and source freeze.

## Result and disposition

**CLOSED / SCREEN GATE FAILED / NO ADVANCE.** Control W-D-L **16-1-23**;
focused depth-2 candidate (top-3 static candidates x 8 trials, 1,800 ms inner
cap) W-D-L **13-0-27**. Paired candidate-minus-control match points **-0.0875**
(95% cluster bootstrap CI **[-0.2500, +0.0750]**); mean paired spread delta
**-18.850** (95% CI **[-58.975, +18.675]**). The preregistered screen gate
(paired MP delta >= +0.02 and spread delta > 0) failed. No adoption, default
change, or retuning on these seeds.

Mean game-total SearchAgent time was **1,333.7 ms control** vs **3,408.2 ms
candidate**; Macondo 18,403.5 vs 17,766.8 ms. Max SearchAgent decision was
**1,671.273 ms control** vs **1,788.195 ms candidate** (zero >2,000/2,050/2,100
ms); Macondo max **2,005.249** vs **2,003.407 ms** (zero >2,050/2,100 ms). Both
40-game arms passed independent outcome-excluding legality, deal-parity,
configuration (candidates 6/3, trials 4/8, depth 1/2, caps 2500/1800, paired
sampling off, legacy utility, max_score reply, KLV2, defaults) and clock audits;
source freeze verified. Action-different game sequences 38/40; first divergence
Search 34 / Macondo 4.

Main seeds `20304249-20304268` are **CONSUMED**; smoke `20304269` is
**INVOKED_RETIRED**. The focused depth-2 route is closed on these seeds.
