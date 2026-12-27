# M1476 results - full depth-2 static-equity inner evaluation vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 100 fresh clusters (200 games per arm).
Control W-D-L 86-1-113; candidate W-D-L 71-0-129.
Paired candidate-minus-control match points -0.0775 (95% cluster CI [-0.1650, 0.0100]); mean spread delta -4.680 ([-19.745, 10.310]).
Mean game-total SearchAgent time control/candidate 947.3/2876.3 ms; Macondo 17668.4/17393.5 ms.
Clock maxima/search-over-2000: control 1985.665ms/0, candidate 1994.783ms/0.
Action differences: {"different_game_move_sequences": 193, "first_divergence_actor_counts": {"macondo-zig-auto": 17, "search": 176}, "games_with_search_action_difference": 193, "identical_game_move_sequences": 7}.
Registered M1476 gate (delta MP >= +0.03, 95% CI lower > 0, spread delta > 0): False. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1476_summary.json`, preregistration, and source freeze.
