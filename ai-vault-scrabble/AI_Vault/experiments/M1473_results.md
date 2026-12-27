# M1473 results - Pareto score/leave/exposure candidate pool screen vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 20 fresh clusters (40 games per arm).
Control W-D-L 17-1-22; candidate W-D-L 19-1-20.
Paired candidate-minus-control match points 0.0500 (95% cluster CI [-0.1000, 0.2000]); mean spread delta 19.600 ([-18.550, 56.700]).
Mean game-total SearchAgent time control/candidate 1099.4/1497.6 ms; Macondo 18443.3/17932.3 ms.
Clock maxima/search-over-2000: control 1989.431ms/0, candidate 752.803ms/0.
Action differences: {"different_game_move_sequences": 37, "first_divergence_actor_counts": {"macondo-zig-auto": 1, "search": 36}, "games_with_search_action_difference": 37, "identical_game_move_sequences": 3}.
Registered screen gate (delta MP >= +0.02 and spread delta > 0): True. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1473_summary.json`, preregistration, and source freeze.
