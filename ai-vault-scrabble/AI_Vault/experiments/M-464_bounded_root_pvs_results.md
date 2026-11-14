# M464 results: PVS in deadline-bounded exact solving

## Implementation and correctness

Added opt-in root-order mode 13 to the deadline-bounded native exact solver and Python bridge. The bounded path probes later root actions with a one-point null window and performs a full-window re-search when a probe beats the incumbent. Both experimental arms preserve the last fully completed root action. Production callers still use mode 0. Release build and targeted Rust exact-perspective/bounded-PVS test passed; the test host required `PYTHONHOME` set to the Python base installation so embedded Python could load `encodings`.

All 36 M458 development positions were run at 100, 300, and 1,000 ms. Every move was legal. All completed solves matched the archived exact utility.

## Results

| Budget | Baseline completes | PVS completes | PVS-only / baseline-only | Paired completed node GM ratio | Frozen conditions |
|---:|---:|---:|---:|---:|---|
| 100 ms | 20/36 | 23/36 | 3 / 0 | 0.934 | Feasibility only |
| 300 ms | 27/36 | 31/36 | 4 / 0 | 0.845 | Median-node condition failed (PVS 295 vs baseline 270) |
| 1,000 ms | 33/36 | 33/36 | 0 / 0 | 0.687 | Required four completion gains not met |

The preregistered joint gate failed. The 300 ms completion signal is promising, and the 1,000 ms node reduction is consistent with M462/M463, but M464 is development-only and does not authorize confirmation or integration. The frozen gate is not weakened.

## Decision

Preserve as a bounded-PVS feasibility signal and falsification of the registered all-budget joint gate. Next run an independent, larger fresh validation across the same fixed 100/300/1,000 ms budget family, with game-group clustered completion analysis and Holm correction. Keep all defaults unchanged.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m464_bounded_root_pvs_analysis.py --preflight`, then run the frozen analyzer.
