# M900 descriptive position audit

This is post-screen descriptive diagnosis, not a second hypothesis test. It uses the already analyzed M900 games and makes no promotion claim.

Across 16 seat-swapped game pairs, the logged action sequences first differed in 10; 8 first differences were Macondo actions, 2 were Mitsake actions, and 6 pairs had identical logged actions throughout.
The rows record the first action mismatch in each game pair. When Macondo diverges first, later Mitsake positions are no longer a same-position comparison. The output logs do not contain per-turn full rack contents, so exact root-candidate reconstruction for those choices is not possible from this block.

| Seed | Game | First mismatch at action | First diverging agent | Same observed pre-state | Control action | Treatment action | Bag before C/T |
|---:|---:|---|---|---|---|---|
| 20297488 | 0 | 1 | macondo-simming | True | 10F BEE 15 (15) | 10F BEEF 27 (27) | 82/82 |
| 20297488 | 1 | 12 | macondo-simming | True | EXCH IIII (0) | EXCH AIII (0) | 37/37 |
| 20297489 | 0 | none (24 actions) | same sequence | yes | — | — | — |
| 20297489 | 1 | none (23 actions) | same sequence | yes | — | — | — |
| 20297490 | 0 | 8 | search | True | D8 PUSSIEr 82 (82) | D7 UPrISES 82 (82) | 48/48 |
| 20297490 | 1 | none (26 actions) | same sequence | yes | — | — | — |
| 20297491 | 0 | none (22 actions) | same sequence | yes | — | — | — |
| 20297491 | 1 | 0 | macondo-simming | True | 8H LINDY 26 (26) | 8H DRILY 26 (26) | 86/86 |
| 20297492 | 0 | 9 | macondo-simming | True | M6 DANCERS 76 (76) | K4 DANCERS 77 (77) | 45/45 |
| 20297492 | 1 | 8 | macondo-simming | True | 8A SCOPA 40 (40) | 8A COPRA 34 (34) | 49/49 |
| 20297493 | 0 | none (21 actions) | same sequence | yes | — | — | — |
| 20297493 | 1 | 14 | macondo-simming | True | F10 GEN 26 (26) | 3H QI 16 (16) | 21/21 |
| 20297494 | 0 | none (22 actions) | same sequence | yes | — | — | — |
| 20297494 | 1 | 17 | search | True | 4B MEM 28 (28) | C7 JIVE 26 (26) | 0/0 |
| 20297495 | 0 | 15 | macondo-simming | True | A1 FOH 33 (33) | 8A GOs 33 (33) | 18/18 |
| 20297495 | 1 | 6 | macondo-simming | True | 9D SIG 19 (19) | 9B KIS 23 (23) | 60/60 |

## Interpretation and follow-up

The observed initial racks and ordered-bag fingerprints matched across arms and seat swaps, but identical positions did not always produce identical first Macondo SIMMING moves. The pinned Macondo source derives a separate random stream for each simulation worker in `montecarlo/montecarlo.go` (`makeRNGs`); `simThreaded` allocates simulation iterations dynamically to goroutines. This is a plausible source of run-to-run variation under the same seed and position, though this audit does not prove that scheduling caused each observed divergence. The randomized eight-cluster comparison remains the registered result; this finding explains why a small screen can be noisy.

The two first Mitsake divergences occur at identical logged pre-states: seed 20297490 game 0 chose the same-scoring 82-point placement under both arms; seed 20297494 game 1, with an empty bag, selected 28 points (`MEM`) under control versus 26 (`JIVE`) under treatment. The latter game finished +55 for control versus a draw for treatment. These are concrete candidates for deeper root-choice diagnosis, but full rack telemetry was not saved, so this block cannot establish whether the two-point move difference caused the game result.

Seed 20297493 game 1 illustrates why later move strings should not be compared as if they were the same position: after a Macondo action first diverged, control later played the 91-point `NOVENAS` while treatment played `NOVA` on a different observed board/bag state. That is descriptive trajectory evidence, not a matched decision comparison.

A follow-up screen should capture each decision's full rack, pre-move CGP/state fingerprint, legal root candidate set, root-equity ranks, evaluated trials, deadline stop reason, and selected move. Before using SIMMING as the evaluator in small paired screens, validate repeated-run determinism at fixed position/thread count; otherwise increase the preregistered number of independent clusters and report opponent variability explicitly. Any follow-up requires a new seed reservation and frozen protocol. No M900 seed is reused.
