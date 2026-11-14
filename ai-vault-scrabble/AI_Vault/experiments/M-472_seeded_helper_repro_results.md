# M472 result: seeded helper repeats the same play

## Disposition

**Protocol feasibility passed** for a single-threaded, two-second `SIMMING_BOT` request on one fixed NWL23 CGP state. The explicitly selected seeded helper completed all three repeated calls and returned the same normalized play each time (`8G GEEZER`). The derived 32-byte helper seed was identical across calls: `507199d159bd75d6bac20e895d7dbf8c7961e5afa962b3eec45c19a849307b0e`. Request times were 1,106.6, 1,072.4, and 1,072.3 ms.

The state-derived helper seed uses SHA-256 domain `mitsake-macondo-cgp-seed-v1`, the frozen 32-byte master seed, and the stripped canonical CGP. The client removes the master seed from the child environment and passes the derived seed expected by the pinned helper. The opt-in `MACONDO_CGP_BOT_EXE` override selects the seeded executable; default helper resolution is unchanged when that variable is absent.

Focused helper/client tests passed (16 tests), including deterministic seed derivation, state sensitivity, helper override, and child environment propagation. This demonstrates repeatability for this one state and one simulation thread. It does **not** establish reproducibility for Macondo's default multi-thread search or guarantee a deterministic move at every state under wall-clock stopping. No game-strength inference.

## Artifacts

- [Preregistration](M-472_seeded_helper_repro_preregistration.md)
- [Implementation freeze](M-472_implementation_freeze.json)
- [Runner](../../../mitsake/scripts/m472_seeded_macondo_repro.py)
- [Repeated request output](M-472_seeded_helper_repro.json)
- [Seed reservation](M-472_seed_reservation.md)
- [M471 provenance erratum](M-471_runtime_provenance_erratum.md)

## Follow-up

Repeat the same identical-CGP reproducibility check under Macondo's default simulation thread count, which is the relevant opponent configuration for a strength panel. If parallel time-limited requests are repeatable, preregister a fresh five-game paired screen using the seeded helper, state-derived seeds, fixed thread count, warmup, and equal Mitsake clocks. Otherwise classify common-random-number pairing as unavailable for that court and use a suitable independent-replication design.
