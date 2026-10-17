# EX-044 — Simulation budget results

## Disposition

**STOP_AT_RUNTIME_GATE** — prefix and main **not run**. No SC-INT strength claim from this id.

## Runtime probe (4 games per arm)

| Field | Value |
| --- | --- |
| Artifact | `EX-044_simulation_budget_probe_20261721_4games.json` |
| `base_seed` | `20261721` (seeds `20261721`–`20261724`) |
| git `HEAD` | `4ee5c1e54821204ae6d306fb7bbf45caa061940d` |
| `movegen_backend` | `python` |
| Control wall (4 games) | 103.16 s |
| Treatment wall (4 games) | 230.16 s |
| Point estimate ×10 | **3333.3 s** |
| Probe wall CV | **0.682** |
| Conservative estimate | **5605.9 s** |
| Ceiling | 1200 s |
| **SC-RUN** | **FAIL** |

Per prereg: probe spreads are not analyzed for adoption when stopped at runtime gate. The paired Δspread on four games (−47.25) is **not** reported as a strength result.

## Skipped stages

- Prefix 10: not started (runtime gate).
- Main 40: not started.

## Next

Lane 2 **EX-045** remains owner-sequential only after EX-044 REJECT or runtime STOP — eligible for a **new** prereg with a lower-cost depth-2 or budget design, not a rerun of this configuration without a new `EX-###`.
