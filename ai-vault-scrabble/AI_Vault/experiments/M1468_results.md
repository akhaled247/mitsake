# M1468 results - independent confirmation of common-rack paired trial sampling vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 60 fresh clusters (120 games per arm).
Control W-D-L 42-0-78; candidate W-D-L 39-0-81.
Paired candidate-minus-control match points -0.0250 (95% cluster CI [-0.1417, 0.0833]); mean spread delta -5.417 ([-24.292, 12.783]).
Mean game-total SearchAgent time control/candidate 1250.8/1141.0 ms; Macondo 17792.6/17855.7 ms.
Clock maxima/search-over-2000: control 1987.000ms/0, candidate 1984.949ms/0.
Action differences: {"different_game_move_sequences": 113, "first_divergence_actor_counts": {"macondo-zig-auto": 12, "search": 101}, "games_with_search_action_difference": 113, "identical_game_move_sequences": 7}.
Registered confirmation gate (both audits pass, delta MP >= +0.03, 95% CI lower > 0, spread delta > 0): False. No adoption or default change from this confirmation alone.

Artifacts: both arm panels/progress/turns/audits, `M1468_summary.json`, preregistration, and source freeze.

## Result and disposition

**CLOSED / CONFIRMATION GATE FAILED / NO ADVANCE.** This is the independent
fresh-seed confirmation of M1466; M1467 was an infrastructure failure excluded
from strength evidence. Control W-D-L **42-0-78**; common-rack paired candidate
W-D-L **39-0-81**. Paired candidate-minus-control match points **-0.0250**
(95% cluster bootstrap CI **[-0.1417, +0.0833]**); mean paired spread delta
**-5.417** (95% CI **[-24.292, +12.783]**). The preregistered confirmation gate
(MP delta >= +0.03, 95% CI lower > 0, and spread delta > 0) failed on every MP
condition. No adoption, default change, or retuning on these seeds.

Mean game-total SearchAgent time was **1,250.8 ms control** vs **1,141.0 ms
candidate**; Macondo 17,792.6 vs 17,855.7 ms. Max SearchAgent decision was
**1,987.000 ms control** vs **1,984.949 ms candidate** (zero >2,000/2,050/2,100
ms); Macondo max **2,032.033** vs **2,004.436 ms** (zero >2,050/2,100 ms). Both
120-game arms passed independent outcome-excluding legality, deal-parity,
config (paired sampling false control/true candidate, trials 4 both, legacy
utility, max_score reply, KLV2, defaults) and clock audits; source freeze
verified. Action-different game sequences 113/120; first divergence Search 101
/ Macondo 12.

Main seeds `20304188-20304247` are **CONSUMED**; smoke `20304248` is
**INVOKED_RETIRED**. The M1466 screen gain did not replicate; the common-rack
paired-sampling route is closed on these seeds.
