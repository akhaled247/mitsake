# M1220 bounded endgame outcome screen closeout

**Mechanism feasible on a small retrospective cohort; no strength inference.** The fixed M1126 depth-2 clusters 01–12 contained eight eligible positions. At a 250 ms native proof budget, the outcome solver completed 3/8 proofs and changed the recorded legal move on 3/8. One changed move had a completed proof; two changed moves were legal incomplete-search fallbacks. The solver respected its reported search budget, but end-to-end API time averaged 392.5 ms and peaked at 2.035 s because setup/root-generation overhead was outside that budget.

This is not enough to integrate: it does not show that the proven category improves on the recorded action, and most changed moves were unproven. Proof categories and game outcomes were not read or persisted. Tile conservation and action legality checks passed. The 250 ms API budget did not guarantee a 250 ms wall bound.

Next development check: on disjoint M1126 clusters 13–24, compare exact W/D/L proof of the outcome solver's chosen action against the recorded action with equal bounded proof budgets. This remains a position diagnostic, not playing-strength evidence. Integration requires a bounded wall solution and a fresh external strength comparison.

Artifacts: M1220 preregistration, results, progress, and `mitsake/scripts/m1220_bounded_endgame_outcome_development.py`.
