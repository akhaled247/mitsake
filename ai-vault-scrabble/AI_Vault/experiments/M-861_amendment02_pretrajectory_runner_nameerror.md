# M861 amendment 02: pre-trajectory runner name error

**Recorded:** 2026-11-22 after v02 focused tests passed, runner exited before the first simulated trajectory, and before any further execution.

## Preserved outcome

Freeze v02 hashes matched. Four focused tests passed. The runner exited with `NameError: name 'state' is not defined` while evaluating the independent-channel agreement gate, before entering any scenario/seed loops. Combined elapsed time was 1.719 seconds. No registered runner PRNG stream or algorithm trajectory was consumed. Preserve v02 output under `children/M-861/tier1_v02_*`; no mechanism inference.

## Repair and seed accounting

Fix only the channel-agreement expression so that the state loop explicitly binds `state` while comparing each treatment observation row with the independent exact row. Preserve the channel, oracle, budgets, action thresholds, and all statistical gates.

Retire attempted seed block `8611001-8611016` under the no-retry rule even though no trajectories were reached. Reserve fresh paired labels `8612001-8612016` for one v03 execution. Keep test-only seeds 8619001/8619002 separate. Record all revised hashes in source freeze v03 before execution. If any v03 test or runner step fails, stop and archive without another repair/replay on v03.
