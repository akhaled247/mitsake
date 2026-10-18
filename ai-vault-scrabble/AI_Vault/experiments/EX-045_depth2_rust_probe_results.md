# EX-045 — Runtime probe results (rust)

## Disposition

**STOP_AT_RUNTIME_GATE** — prefix and main **not run**. No SC-INT strength claim from this id.

Probe paired spreads are **not** analyzed for adoption when stopped at runtime gate (per prereg). The 4-game paired Δspread (−65.5) is noted in JSON only, not a strength result.

## Runtime probe (4 games per arm)

| Field | Value |
| --- | --- |
| Artifact | `EX-045_depth2_rust_probe_20261761_4games.json` |
| `base_seed` | `20261761` (seeds `20261761`–`20261764`) |
| `search_engine` | `rust` |
| git `HEAD` | `f55bba23cdef6c55f89adc533834a3d698c8dd60` |
| Control wall (4 games, depth 1) | 66.50 s |
| Treatment wall (4 games, depth 2) | 127.00 s |
| Point estimate ×10 | **1935.0 s** |
| Probe wall CV | **0.632** |
| Conservative estimate | **3157.2 s** |
| Ceiling | 1200 s |
| **SC-RUN** | **FAIL** |

## Profile (prior stage)

SC1-PROFILE **PASS** — ratio **0.638** on rust three-fixture profile (`EX-045_depth2_rust_profile_results.md`).

## Skipped stages

- Prefix 10: not started (runtime gate).
- Main 40: not started.

## Next

New `EX-###` if depth-2 cost or cap changes; do not revise EX-045 prereg thresholds post hoc.
