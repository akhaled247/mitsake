# Session 266 - M555 exact matrix subgame solver

M555 implemented independent row-maximin and column-minimax LPs. Five analytic fixtures and 100 seeded rectangular games passed; maximum primal/dual gap 4.44e-15. A separate support-enumeration oracle agreed on 46 small nondegenerate/equal-support cases. Local runtime was 0.535s. Pre-run frozen hashes all matched after evaluation.

This proves only a normal-form matrix solver. It does not compile Scrabble game states, chance draws, private racks, perfect-recall information sets, or spread-valued terminal outcomes. No competitive seeds were used; champion/default/EX-182 remain unchanged.

Prior related failures constrain the next experiment: EX-241 generic MCCFR lost by 54.8 points paired; EX-242 ISMCTS was crushed; EX-246 one-bag staged search was crushed and completed zero refinement worlds. Do not repeat these packages unchanged.

Artifacts: `experiments/M-555_general_zero_sum_subgame_solver_preregistration.md`, `M-555_implementation_freeze.json`, `M-555_zero_sum_subgame_solver.json`, `M-555_integrity_audit.json`, `M-555_general_zero_sum_subgame_solver_results.md`, and `mitsake/scripts/m555_zero_sum_subgame_solver.py`.

Next route M556: construct one tiny actual Scrabble signaling extensive-form tree from legal transitions; preserve chance probabilities and each player information set; use actual final spread; compare sequence-form equilibrium against independent legal-policy enumeration. Falsify if payoffs must be copied from the paper or if compiled information sets fail oracle parity. No strength panel until mechanism/compiler passes.
