# M557 results: exact score-spread tail feasibility

**Status: failed at both preregistered budgets.** The eight branch states were legal, each reached an empty bag with 12 rack tiles, and all tile invariants held. Rust bounded exact minimax completed 0/8 branches at the original 2,000ms limit. After the preregistered retry1 amendment at the project exploration cap of 6,000ms, it still completed 0/8. No exact values were emitted, so no Python/Rust parity comparisons ran.

At 2 seconds, branches expanded 31,017-71,338 nodes. At 6 seconds they expanded 104,127-163,127 nodes before the time bound. The 6-second search was therefore doing work, but exact termination was beyond this budget for every branch. The test does not falsify the minimax value or sequence-form method in principle; it shows that this exact tail oracle cannot support this 12-tile subgame at the available per-decision exploration clock.

The input fixture and harness passed their integrity checks: 22/22 original frozen hashes and 25/25 retry1 hashes matched. There were no benchmark seeds, strength results, engine changes, or champion/default changes. The retry was not pooled with the original run.

Reproduce both bounded attempts from repository root:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m557_exact_spread_tail_feasibility.py
mitsake/.venv/Scripts/python.exe mitsake/scripts/m557_exact_spread_tail_feasibility_retry1.py
```

Artifacts: M557 preregistration, runner amendment, original/retry1 freezes, raw branch JSON, and both integrity audits.

**Next:** audit which final-rack plays actually end the game after each legal response and obtain their exact settled spreads directly from `Game.apply`. Keep unresolved nonterminal branches explicitly unknown. This tests whether useful payoff structure is available without the infeasible full exact tail search; it is not a substitute strength result.
