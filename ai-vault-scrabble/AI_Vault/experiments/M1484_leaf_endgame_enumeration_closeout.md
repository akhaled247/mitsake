# M1484 closeout: leaf-endgame enumeration infeasible on current solver

**Status: CLOSED / FEASIBILITY GATE FAILED / NO OFFICIAL SEEDS.**

M1484 applied the T09 cheapest falsification to the current bounded endgame
solver on 20 fresh local NWL23/WESPA `bag=1-3` roots. For each root, the
highest-equity bag-emptying play was selected and every distinct hidden
bag/opponent-rack split was enumerated; each split was attempted with the
existing `native_solve_endgame_outcome_bounded` (200 ms per split cap, 2,000 ms
per-root budget).

**Result: 0/20 roots completed full enumeration within 2,000 ms.** Complete
fraction was 0/20 (gate required >=16/20); median root solver wall was
1,999.07 ms and max 1,999.54 ms. Bag-3 roots had 48-92 splits and processed
only 12-14 within budget (0-1 completed); bag-2 roots had 14-36 splits and
processed 11-16 (0-6 completed); even bag-1 roots with 6-8 splits processed all
splits but completed only 0-7 of them. The first script attempt stopped before
any root measurement on a tile-invariant check because the preregistration
inequality had been reversed; the preregistration and filter were corrected to
`k >= bag` (playing at least as many tiles as remain in the bag empties it)
before this run.

The T09 enumerated-leaf route is closed on the current threshold-6/outcome-
bounded solver as infeasible on this cohort: no native implementation,
official seed reservation, engine/default change, or strength claim.

Artifacts: `M1484_leaf_endgame_enumeration_preregistration.md`,
`M1484_development_diagnostic.json`, and
`mitsake/scripts/m1484_leaf_endgame_enumeration_diagnostic.py`.
