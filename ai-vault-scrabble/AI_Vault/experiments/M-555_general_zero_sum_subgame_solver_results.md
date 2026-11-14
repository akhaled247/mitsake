# M555 results: exact zero-sum matrix subgame solver

**Status: matrix-game feasibility gate passed.** The two independently formulated HiGHS linear programs solved the five analytic fixtures and all 100 preregistered seeded games. The M554 signaling payoff matrix returned each first-action probability as 2/3, value -1/3, and a 1.1e-16 primal/dual gap. Matching pennies, rock-paper-scissors, a dominated row, and a rectangular known-value matrix also passed their analytic gates.

For the 100 integer matrices (2-6 rows, 2-5 columns), all returned valid distributions and finite primal/dual values. Maximum absolute duality gap was 4.44e-15. The separate support-enumeration oracle found matching equilibria on 46 small nondegenerate/equal-support cases; it did not cover 54 degenerate or unequal-support cases, which remained checked by both LPs and primal/dual feasibility. Runtime for the full local workload was 0.535 seconds.

This is only an exact finite matrix-game primitive. It does **not** compile Scrabble game trees, model chance and private-rack information sets, independently reconstruct the published M554 payoff matrix, use actual spread payoffs, or establish that mixed play improves Macondo match strength. No engine code, defaults, champion, benchmark seeds, or promotion state changed.

Reproduce from repository root:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m555_zero_sum_subgame_solver.py
```

Artifacts: `M-555_general_zero_sum_subgame_solver_preregistration.md`, `M-555_implementation_freeze.json`, `mitsake/scripts/m555_zero_sum_subgame_solver.py`, raw `M-555_zero_sum_subgame_solver.json`, and post-run `M-555_integrity_audit.json`.

**Next falsifier:** verify whether a tiny actual Scrabble signaling tree can be compiled into a perfect-recall extensive-form representation whose sequence-form solution agrees with an independently enumerated normal-form policy oracle. Stop before strength evaluation if legal actions, chance weights, player observations, or spread utility cannot be derived without importing the source's answer matrix.
