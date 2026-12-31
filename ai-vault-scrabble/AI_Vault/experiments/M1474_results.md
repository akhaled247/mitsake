# M1474 results - independent confirmation of Pareto score/leave/exposure candidate pool vs Macondo go auto

Both arms passed outcome-excluding integrity/clock audits on 60 fresh clusters (120 games per arm).
Control W-D-L 56-0-64; candidate W-D-L 56-1-63.
Paired candidate-minus-control match points 0.0042 (95% cluster CI [-0.1000, 0.1083]); mean spread delta -4.850 ([-23.883, 14.250]).
Mean game-total SearchAgent time control/candidate 918.9/1290.5 ms; Macondo 17783.3/17470.2 ms.
Clock maxima/search-over-2000: control 2044.891ms/1, candidate 1987.284ms/0.
Action differences: {"different_game_move_sequences": 118, "first_divergence_actor_counts": {"macondo-zig-auto": 21, "search": 97}, "games_with_search_action_difference": 117, "identical_game_move_sequences": 2}.
Registered confirmation gate (delta MP >= +0.03, 95% CI lower > 0, spread delta > 0): False. No adoption or default change.

Artifacts: both arm panels/progress/turns/audits, `M1474_summary.json`, preregistration, and source freeze.
