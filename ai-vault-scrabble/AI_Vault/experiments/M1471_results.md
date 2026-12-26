# M1471 results - full depth-2 6x4 spread screen vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 20 fresh clusters (40 games per arm).
Control W-D-L 18-0-22; candidate W-D-L 16-0-24.
Paired candidate-minus-control match points -0.0500 (95% cluster CI [-0.1750, 0.1000]); mean spread delta -15.575 ([-37.800, 7.425]).
Mean game-total SearchAgent time control/candidate 1012.4/3067.7 ms; Macondo 17330.4/17641.8 ms.
Clock maxima/search-over-2000: control 1008.091ms/0, candidate 1666.383ms/0.
Action differences: {"different_game_move_sequences": 37, "first_divergence_actor_counts": {"macondo-zig-auto": 3, "search": 34}, "games_with_search_action_difference": 37, "identical_game_move_sequences": 3}.
Registered screen gate (delta MP >= +0.02 and spread delta > 0): False. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1471_summary.json`, preregistration, and source freeze.

## Result and disposition

**CLOSED / SCREEN GATE FAILED / NO ADVANCE.** Control W-D-L **18-0-22**;
full depth-2 6x4 spread candidate W-D-L **16-0-24**. Paired
candidate-minus-control match points **-0.0500** (95% cluster bootstrap CI
**[-0.1750, +0.1000]**); mean paired spread delta **-15.575** (95% CI
**[-37.800, +7.425]**). The preregistered screen gate (paired MP delta
>= +0.02 and spread delta > 0) failed. No adoption, default change, or
retuning on these seeds.

Mean game-total SearchAgent time was **1,012.4 ms control** vs **3,067.7 ms
candidate**; Macondo 17,330.4 vs 17,641.8 ms. Max SearchAgent decision was
**1,008.091 ms control** vs **1,666.383 ms candidate** (zero >2,000/2,050/2,100
ms); Macondo max **2,010.504** vs **2,003.522 ms** (zero >2,050/2,100 ms). Both
40-game arms passed independent outcome-excluding legality, deal-parity,
configuration (candidates 6 and trials 4 both, depth 1/2, caps 2500/1800,
paired sampling off, legacy utility, max_score reply, KLV2, defaults) and clock
audits; source freeze verified. Action-different game sequences 37/40; first
divergence Search 34 / Macondo 3.

Main seeds `20304270-20304289` are **CONSUMED**; smoke `20304290` is
**INVOKED_RETIRED**. The full depth-2 6x4 route is closed on these seeds, and
the depth-2 family now has negative full-game evidence after neutral/negative
development proxies.
