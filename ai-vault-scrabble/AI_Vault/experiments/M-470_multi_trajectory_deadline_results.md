# M470 result: 300 ms reserve passes the warmed multi-trajectory feasibility gate

## Disposition

**Fixed-state timing feasibility passed.** Across 32 states from four fresh deterministic greedy trajectories, treatment reserve 300 ms produced zero decision overruns; the no-reserve control had ten. No move-strength or Macondo result is inferred.

## Measurements

The native bridge/NWL23 trie warmup took 1,359.368 ms and was excluded from timed decisions but reported separately. Each of 32 fixed states was evaluated twice per arm (64 decisions/arm). Control (0 ms reserve) exceeded 1,200 ms on 10/64 calls, maximum 1,464.252 ms, median 588.329 ms. Treatment (300 ms reserve) exceeded the ceiling on 0/64 calls, maximum 1,084.023 ms, median 595.589 ms. Every trajectory had zero treatment overruns; the control overrun counts by trajectory were 5, 3, 0, and 2. Treatment's observed maximum remained 115.977 ms below the limit.

The registered gate (control >=6 overruns, treatment zero, treatment max <=1,200 ms, all four trajectories represented) passed. The state set is still a fixed greedy-generated timing corpus, so this authorizes only a five-game Macondo feasibility/strength exploration screen with both arms warmed and the same 300 ms reserve. It does not validate 300 ms over every possible state and does not establish strength.

## Artifacts

- [Preregistration](M-470_multi_trajectory_deadline_preregistration.md)
- [Implementation freeze](M-470_implementation_freeze.json)
- [Runner](../../../mitsake/scripts/m470_multi_trajectory_deadline.py)
- [Raw rows](M-470_multi_trajectory_timing.json)
- [Seed reservation](M-470_seed_reservation.md)

## Next

Add an opt-in, measured native/trie warmup to the Macondo panel runner, then preregister five fresh paired `macondo-simming` games with root order 0 vs 13, equal 1,200 ms deadlines, identical 300 ms reserve, and per-turn telemetry. Keep the official court and defaults unchanged.
