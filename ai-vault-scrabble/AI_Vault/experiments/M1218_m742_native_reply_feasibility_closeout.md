# M1218 closeout: native reply enumeration did not make M742 feasible

The fresh fixture with development seed 12180001 built in 2.900 seconds (41 board tiles, bag count 45, 95 legal roots). On the first reply state, Python and Rust native complete move lists matched exactly across 501 legal moves, including placement identity, blanks, and score.

The candidate then built the unchanged M742 three-world/two-root/two-reply tree using native exact reply generation. It exceeded the registered 120-second parent cap before tree completion. No tree structure, compiled game, solver output, or hidden-state data were persisted. The seed is retired. The direct native-substitution path did not meet feasibility; no strength claim or source integration follows.

Evidence: M1218 preregistration, progress log, and `mitsake/scripts/m1218_m742_native_reply_feasibility.py`.
