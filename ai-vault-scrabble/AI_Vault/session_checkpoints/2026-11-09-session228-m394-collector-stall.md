# Session 228 ? M-394 collector runtime stall

M-394 had a complete preregistration and 26-file implementation/input freeze, verified before collection. Focused tests and compilation passed (5 tests). The 40-game M-357 macondo-simming observation run was stopped after its second game ceased flushing trace rows for about ten minutes at turn 24 while the Python engine remained CPU-active. The collector lacked a game-level process watchdog.

Partial trace: 47 rows, seeds 20266899 and 20266900 only; SHA-256 recorded in `M-394_fresh_protected_incumbent_results.json`. No panel result, M-310 audit, root selection, or evaluator calls. Retire all seeds 20266899-20266938 without retries. The algorithm hypothesis is untested; this is collector-feasibility evidence only.

Next: M-395, build and test a process-isolated per-game watchdog with progress journal and bounded kill/reap; preregister a tiny feasibility probe before collecting. Do not repeat the current Macondo observation setup unchanged. Keep production champion/default/EX-182 untouched.
