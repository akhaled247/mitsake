# M473 result: seeded helper repeats at Macondo's default thread count

## Disposition

**Repeatability feasibility passed** on the current 16-thread host. Three identical, two-second `SIMMING_BOT` requests on the same NWL23 CGP, using the seeded Macondo v0.13.8 helper and M472's state-derived seed procedure, all returned `8F NEUTRON`. Calls completed in 1,226.1, 1,158.5, and 1,124.3 ms. The per-position derived seed was `338ff4c817bb8a11d4ef0325f09f0f45107087649420f3a7ae2d35fbbc2c76a6`.

The helper ran with the Macondo default of 16 simulation threads (`MACONDO_BOT_SIM_THREADS` unset). This validates repeatability for one position and these wall-clock stopping conditions; it does not prove every state/position is deterministic. It is sufficient to preregister a five-game screen that pins 16 threads, the seeded helper binary, and per-CGP derived seeds, while preserving the prior screen gates.

## Artifacts

- [Preregistration](M-473_parallel_seeded_repro_preregistration.md)
- [Implementation freeze](M-473_implementation_freeze.json)
- [Runner](../../../mitsake/scripts/m473_parallel_seeded_repro.py)
- [Repeated request output](M-473_parallel_repro.json)
- [Seed reservation](M-473_seed_reservation.md)

No strength or Macondo match was run in M473.
