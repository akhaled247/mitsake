# M-1055 closeout — exact endgame threshold feasibility

**Status: INTERRUPTED / NO INFERENCE / NO MATCH.** M-1054 paired depth-1 path failed the frozen per-position 300 ms bound (314.7 ms once) and was removed. M-1055 targeted the existing exact endgame threshold 10 against champion threshold 6.

The fixed NWL23 seed/turn cohort and eligibility rule were recorded before measurement. The first `GreedyAgent` fixture-generation attempt was stopped before a selected position or search result; it was too slow. Before any result was observed, the preregistration and runner were amended to use a deterministic seeded `RandomAgent` for both seats, still selecting the first three eligible states in the same fixed cohort and order. The amended attempt also produced no selected state or profile before interruption. No eligible states were substituted, and no comparison or games were run.

Focused existing regression `tests/test_endgame.py::test_expanded_threshold_solves_eight_rack_tiles` passed. This confirms the shipped threshold-10 path on its synthetic fixture only; it does not establish real-position activation or clock compliance. No engine source changed. No seeds were reserved or consumed. M1038 remains held and untouched.

Artifacts: preregistration `M-1055_exact_late_endgame_local_screen_preregistration.md`; runner `mitsake/scripts/m1055_exact_late_endgame_screen.py`. Next: optimize the fixture-generation route before prospectively registering a new bounded cohort, or choose a different already validated quality opportunity. Do not start a match from this incomplete screen.
