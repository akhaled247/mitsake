# M690 disposition: paired-scenario root best-arm identification

**Date:** 2026-11-16. **Primary family:** Compute allocation, sampling, and metareasoning (substantive streak 1 after M689 Root candidate generation/action support). **Disposition:** Tier 2 infeasible; PSSH quality hypothesis unadjudicated.

## Correctness and implementation freeze

Tier 1 passed 15/15 focused tests. The tested contracts included fixed 24-call schedules, selector isolation from unrequested rewards/references, legal top-four support, public hidden-world/RNG invariance, tile conservation, native maximum-score reply parity, terminal/no-play handling, reference stability, and analysis bootstrap behavior. Durable artifacts: `M-690_tier1_results.json` and `M-690_tier1_pytest.log`.

The pre-data freeze covered 62 source/data inputs and the loaded native extension. Freeze SHA-256: `a0c494e7c1bf25e8031818027e215f5c781fae4b84a4f88f29f13ba0085c8834`; native extension SHA-256: `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`. All frozen input hashes were verified before collection and again by the Tier 2 runner.

## Tier 2 feasibility result

One label-blind collection attempt on reserved local seeds 6901101-6901300 found 12 eligible public roots in 12 attempted games, exactly four per phase. The collection persisted no opponent rack, ordered bag, actions, or rollout outcomes. Collection SHA-256: `fdaa0438c608ebb8f653fb6de662c23efe40c2e1dd3387763437c5e3bb624910`.

The parent-isolated worker for the first opening root hit the preregistered 30-second hard cap (30,027.3ms). Zero of 12 roots completed; no allocation recommendations, rollout rewards, reference means, or source-game outcomes were persisted. Tier 2 result SHA-256: `1491bb194a1937c2fe4a97dfb1642b9b33af16ca0f7ac34ecb0aa0fc205df19d`. The 20-minute total cap was not approached. The one-shot frame is retired in full; do not rerun it, loosen caps, or open any reference values.

## Interpretation

M690 cannot distinguish PSSH from UCB1 because not even one position completed. This is a resource-feasibility failure for the frozen measurement procedure, not evidence for or against either allocator's decision quality. The code requests up to 24 shared exploration rollouts plus 1,024 independent reference rollouts per position, each executing a two-decision simulation with native reply generation. The worker timed out before emitting stage telemetry, so the precise cost bottleneck is unknown; it is not valid to attribute the timeout to one stage without measurement.

No development or heldout seed frame was reserved or collected. No Macondo seeds, competitive matches, strength inference, default/champion/EX-182 change, or promotion occurred. The global champion remains guarded legacy Rust depth-1 6x4.

## Reproduction and artifacts

- Preregistration and amendments: `M-690_paired_scenario_successive_halving_preregistration.md`, `M-690_preregistration_amendment01.md` through `07.md`
- Tier 1: `M-690_tier1_results.json`, `M-690_tier1_pytest.log`
- Implementation freeze: `M-690_implementation_freeze.json`
- Public-only source cohort: `M-690_pilot_positions.json`
- Parent-enforced feasibility: `M-690_runtime_preflight.json`
- Pilot readiness record: `M-690_tier1_freeze_and_pilot_reservation.md` (status superseded by this disposition)

Collection command, from `mitsake/`: `\.venv\Scripts\python.exe scripts\m690_collect_positions.py pilot`. The Tier 2 command was `\.venv\Scripts\python.exe scripts\m690_runtime_preflight.py`; it must not be repeated because the result is one-shot.

The next research cycle should preserve the observation that the fixed reference protocol is too expensive for a 30-second root budget and investigate a structurally different compute-allocation method. The exact stage cost needs a new preregistered diagnostic and fresh positions; do not use this retired pilot for tuning.
