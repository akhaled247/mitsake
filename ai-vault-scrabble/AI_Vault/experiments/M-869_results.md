# M869 results: phase-conditioned policy QD bootstrap stop

**Outcome:** registered initial-archive feasibility failed; held-out coverage gate was not applicable. This is adverse source-generation evidence for the frozen initial policy population, not a playing-strength result.

## Integrity and execution

- M869 v04 source input audit: all 18 frozen hashes matched before tests and before runner execution.
- Focused verification: **8 passed in 8.36s** under Python 3.13.14, `SCRABBLE_ENGINE=python`, `SCRABBLE_NATIVE=0`. This included deterministic same-seed full-game action-digest/reachable-descriptor replay.
- One-shot runner completed 32 paired discovery seed identities / 64 full games in **136.029s**, below 600s. Every recorded game row completed.
- Initial policy population: 8 phase-conditioned programs, 4 treatment games/program. Greedy control ran on the same 32 initial tile-shuffle seeds.
- Treatment: **0/32** games yielded a first eligible root; descriptor archive empty. Per the frozen stop rule, child programs and held-out seeds were not invoked.
- Greedy control: **2/32** eligible roots, one at seed 8691003 in descriptor `(1,1,2)` and one at 8691024 in `(0,0,2)`. These are different parity halves and different cells; control has zero parity-common cells in this small discovery frame. No root states, racks, moves, or values were persisted.
- Terminal status `INITIAL_ARCHIVE_EMPTY`; held-out pairs 0; primary gate not applicable. The script stopped before all 64 discovery labels by design. Because the preregistration retires the full reservation on any invocation, retire **8691001-8691096**, including uninvoked labels; never replay them.
- Event integrity audit: 64 rows, only the six permitted keys, 32 unique seeds in 8691001-8691032, all complete, balanced 32 treatment/32 control; result digest matches raw event rows. Raw SHA-256: events `9d14d01e307e9dd7154086b671564a2fb6ad5d9b4c658745052f51229ee15a78`; result `2bb9a5c5781dbfca08ec70dd608f65ae85e0676648f3eafa61004f3bc19c8712`.

## Interpretation and falsification

The frozen initial eight public-view phase-switch policies failed to seed even one descriptor elite on their 32 assigned discovery deals, while Greedy reached two distinct eligible cells. This rejects the registered *initial-population bootstrap at this budget* and prevents the QD variation/archive phase from being evaluated. It is not evidence that all phase-conditioned policies or MAP-Elites fail, and not a held-out coverage comparison. Because no treatment root survived, there is no basis to inspect behavior or retune those programs on the same seeds. Preserve this result and seed retirement; no rerun, seed extension, or parameter repair.

A useful mechanistic question for the next slate: did the policy genome's tile-throughput/late-board switch cause it to skip the narrow full-rack low-bag window, or was the zero-hit outcome ordinary low-rate sampling? M869 did not retain enough public state detail to distinguish them. Next cycle should compare at least three distinct families and consider a fresh, predeclared bootstrap using an empirically viable public policy as a stepping stone. No strength, regret, default, or champion inference.

## Reproduction

From `mitsake/`, set `SCRABBLE_ENGINE=python`, `SCRABBLE_NATIVE=0` and run the focused test and one-shot runner commands in `M-869_qd_policy_source_freeze_v04.md`. The runner is deliberately one-shot and refuses existing output files. Do not replay after this result.
