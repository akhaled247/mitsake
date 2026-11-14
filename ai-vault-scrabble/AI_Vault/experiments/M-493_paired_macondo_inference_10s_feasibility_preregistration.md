# M493 ? 10s paired Macondo inference feasibility screen

Registered before collection. Feasibility only, following M489 and M492 context-deadline panics. This does not measure strength and is not the official ladder/promotion court.

## Question

Does increasing both agents' nominal decision context to 10,000ms allow Macondo v0.13.9's `SIMMING_BOT` and `SIMMING_INFER_BOT` to complete a small paired panel without the endgame empty-candidate panic? Macondo 3s failures were rare; this is a bounded feasibility probe, not a claim that 10s eliminates all failures.

## Frozen configuration

- Five fresh common seeds: 20268293?20268297; run each once against `SIMMING_BOT` and once against `SIMMING_INFER_BOT` (10 total games), same starting-seat assignment within each pair.
- Mitsake: EX-182 architecture/settings as M492, with depth-2 context cap raised to 10,000ms.
- Macondo: v0.13.9 (`8a2a24b`), NWL23, one simulation thread, 10,000ms decision context, same seeded helper and data/runtime; 15s subprocess safety timeout.
- 7,200s total cap, no retries, substitutions, or replacements. Freeze inputs before collection.

## Feasibility gate

Pass only if all ten games complete legally with no truncation, process failure, or context-deadline panic and all seeds/configurations match. Any failure retires the whole block. Record context and end-to-end timing, but do not compute or report comparative strength statistics. A pass only permits a separately preregistered 10s paired inference ablation on fresh seeds.

## Reproduction

From `mitsake/`, run EX043 once per mode with base seed 20268293 and five games each. Change only experiment ID, opponent between `macondo-simming` and `macondo-simming-infer`, output paths, and set both `--search-rollout-depth-ms-cap 10000` and `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0`. Keep one thread, master seed, helper timeout and other EX-182 flags fixed.
