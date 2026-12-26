# M1366 closeout — symbolic endgame ordering rejected

**Disposition: closed / no advance.** The frozen M669 symbolic ranker was tested as an internal alpha-beta action order against the existing bounded-solver order. All eight six-tile synthetic searches completed and returned identical exact values and best actions. Candidate/control node ratios had median **0.914975**, missing the registered <=0.90 gate; the worst ratio was **2.388**, failing the <=1.20 per-fixture guard. No timing or strength inference is available.

The smoke found and corrected three harness/activation issues before the final activated run; amendments preserve the original node and exact-parity gates. In the activated run, the bounded solver's mode-4 path was confirmed active. The final synthetic fixture gate failed, so no fresh reachable cohort or opponent panel was started. The opt-in implementation was removed, and `mitsake/scrabble_native/src/endgame.rs` has no remaining M1366 diff.

Artifacts: preregistration and five protocol amendments, plus `M1366_symbolic_endgame_ordering_screen.json`. The M669 model remains closed to refitting; its historical held-out data were not accessed for this experiment.
