# M-245: chess history-heuristic transfer

## Survey result

Chess search has a distinct untried move-ordering mechanism: Schaeffer's history heuristic dynamically increases the ordering priority of moves that previously caused alpha-beta cutoffs. The original report found lower chess-search runtime from this inexpensive feedback signal ([Jonathan Schaeffer, “The History Heuristic,” ICGA Journal 6(3), 1983](https://journals.sagepub.com/doi/10.3233/ICG-1983-6305)). This is separate from EX-235's transposition-bound correctness change and from previously tested clock allocation, quiescence, and PUCT allocation.

## Transfer to Mitsake

In the exact empty-bag solver, legal actions are regenerated at each node and currently use move-generator ordering. A per-solve history table can reward the action that caused an alpha-beta cutoff, keyed by acting player and a stable Scrabble action signature (placed tiles, orientation, and main word). Order later actions by descending history score while preserving generator order on ties. Use remaining-rack tiles as the search-depth proxy and add its square on a cutoff. Do not change alpha-beta windows, bound semantics, action legality, state evaluation, root policy, threshold, or rollout search.

The transfer is deliberately limited to exact endgames. Panel exposure may be small, and this mechanism is a speed hypothesis rather than a new position evaluator. Record exact-solve nodes and runtime; the confirm remains the sole strength decision.

## Provenance

Only the published dynamic move-ordering mechanism is adapted. No chess code, opening data, or evaluation tables are copied.
