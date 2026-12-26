# M1306 protocol amendment 02 — one root per seed

The second Stage A attempt used fresh development seeds 13060033–13060064 and correctly reached the 12-root target, but its postcondition found repeated seed IDs. Inspection showed the collection loop kept recording later eligible turns from a seed before reaching the global target, contrary to the fixed one-view-per-seed plan. No game outcomes were evaluated and no output artifact was written. The affected seed range is retired from this preflight.

The runner now stops after the first eligible root in each seed. All other Stage A rules are unchanged. Recovery uses the disjoint development range 13060065–13060096.
