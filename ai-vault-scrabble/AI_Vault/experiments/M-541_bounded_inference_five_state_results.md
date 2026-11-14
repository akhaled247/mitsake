# M541 five-state deadline-bound inference diagnostic results

**Date:** 2026-11-13. **Classification:** opened-trace mechanism screen; no independent confirmation or strength evidence.

## Gate result

All five exact parity checks passed; inference was attempted in all five calls; no process timeout occurred. The preregistered feasibility gate **failed**: only 1/5 calls stayed within 3.5s process wall, versus the required 5/5. The contexts expired in every call.

| Position | Wall | Inference time | Mini-sims / 10 | Posterior racks | LiftBits | Context status |
|---|---:|---:|---:|---:|---:|---|
| seed20269678_game0 | 3.76s | 3.54s | 6/10 | 265 | -1.185 | context deadline exceeded |
| seed20269679_game1 | 3.26s | 3.12s | 6/10 | 1778 | +1.318 | context deadline exceeded |
| seed20269680_game2 | 3.54s | 3.41s | 6/10 | 1577 | +0.995 | context deadline exceeded |
| seed20269681_game3 | 3.52s | 3.38s | 7/10 | 37926 | -0.624 | context deadline exceeded |
| seed20269682_game4 | 3.75s | 3.52s | 4/10 | 669 | -0.785 | context deadline exceeded |

Bounded inference used 4-7 of the requested ten mini-simulations; true-leave LiftBits were positive in 2/5 states. For comparison, the unbounded M539 budget10 calls were positive in 3/5, but the cohorts are the same opened states and this comparison is descriptive. Context propagation works, but a hard 3-second decision cap does not reliably keep total process wall below 3.5s, and partial posterior quality is mixed. Do not promote this policy or infer move-strength improvement.

All frozen hashes match. See `M-541_bounded_inference_five_state.json`, `M-541_integrity_audit.json`, preregistration and freeze. No production setting changed. The next useful step is a fresh unopened history cohort with source behavior and clock accounting frozen before collection.
