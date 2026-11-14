# Session 251 - M539 history-aware posterior diagnostic

## Verified state

- Mission remains active; champion/default unchanged; rung 13 remains blocked. No fresh competitive seeds used; next competitive seed remains `20269698`.
- M532-M535 did not exercise inference: their CGP fixtures had no move events. M536 directly observed RangeFinder preparation fail with `no events`; preserve those runs as simming-fallback timing only.
- M537 established exact history reconstruction from GCG. M538 had invalid geometry on three fixtures. M539 corrected the serializer and all five fixtures passed exact parity (event count, side to move, bag size).
- M539 ran 15/15 inference calls with complete posteriors and no process timeout. Budget10 true-leave LiftBits: `+0.915,+1.331,+1.267,-0.071,-0.517`; directional gate 3/5 passed exactly. Budget1 was prior-equivalent.
- All 15 decisions reported `context deadline exceeded` at the frozen 3s timeout; budget10 inference median was 5.52s. No playing-strength or usable-within-clock conclusion. All 25 frozen file hashes match.

## Artifacts

Preregistration, freeze, audit, raw JSON, and results report are `experiments/M-539_*`. Runner: `mitsake/scripts/m539_corrected_gcg_true_leave_diagnostic.py`. Reproduction: `mitsake\.venv\Scripts\python.exe mitsake\scripts\m539_corrected_gcg_true_leave_diagnostic.py`.

## Exact continuation

1. Inspect pinned Macondo v0.13.9 `BestPlay` context wiring and RangeFinder/Inference cancellation/return behavior to explain successful complete posterior telemetry after deadline expiry.
2. Preregister M540 to test bounded inference allocation under a controlled decision deadline. Do not alter the deadline after observing candidate outcomes. Include an inference-disabled control and record posterior utility, selected action, completion status, and wall time.
3. If a feasible policy exists, gather a fresh unopened history cohort, then test against ordinary play under fair compute; M530/M538/M539 states remain discovery-only.
4. Maintain no seed consumption until a fresh competitive experiment is registered. No production defaults/champion changes absent official promotion evidence.
