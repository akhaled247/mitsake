# EX-045 — Profile gate (rust)

## Disposition

**PASS** — SC1-PROFILE wall ratio ≤ **2.05**; proceed to runtime probe (SC1-5).

## Run

| Field | Value |
| --- | --- |
| Command | `SCRABBLE_ENGINE=rust` `.venv\Scripts\python.exe scripts/ex045_depth2_rust.py --stage profile --json-out AI_Vault/experiments/EX-045_depth2_rust_profile_20261761.json` |
| Artifact | `EX-045_depth2_rust_profile_20261761.json` |
| `search_engine` | `rust` |
| git `HEAD` | `f55bba23cdef6c55f89adc533834a3d698c8dd60` |
| Fixtures | Three (`profile_search_three_positions.py` family) |
| Control Σ wall (depth 1) | **4.946 s** |
| Treatment Σ wall (depth 2) | **3.154 s** |
| **Ratio** (treatment / control) | **0.638** |
| Threshold | **2.05** |
| **SC1-PROFILE** | **PASS** |

Post-R1 rust path; ratio differs from EX-017 native failure (3.878). Not a strength claim.

## Next

Runtime probe 4+4 @ `20261761` per prereg (SC-RUN).
