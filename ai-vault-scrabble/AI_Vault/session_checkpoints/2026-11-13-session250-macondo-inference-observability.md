# Session 250 checkpoint - Macondo inference execution diagnostic (2026-11-13)

## Current authority

- Objective remains NWL23 general playing strength under the EX-182 court. Champion/default unchanged; rung 13 remains blocked.
- M530 spent seed block 20269678-20269697 on calibration. Next fresh competitive seed: 20269698, not reserved or consumed by M531-M535.
- Preserve broad preexisting dirty worktree; no commit, push, reset, or cleanup.

## Evidence

- M530 tau6 calibration failed vs uniform: 0.39% worse, game-cluster interval crossed zero, 5/20 games favored tau6. Close temperature-only recalibration. Helper source rebuild provenance gap documented.
- M531 pinned Macondo v0.13.9 source audit: strongest runnable opponent unresolved; SIMMING_INFER_BOT default inference wall limit is 20s from Background context, FAST_ML_BOT hit ONNX API mismatch, and SIMMING_WITH_ML_EVAL_BOT is not a simming code in `HasSimming`.
- M532 optional inference controls compiled/tested; all nine budgeted process-wall calls exceeded 3s on fixed state with CGO disabled. M533 exact-state CGO-enabled replication also missed all nine. M533 raw runner metadata incorrectly says CGO disabled; report/audit correct this without modifying raw observations.
- M534 measured inside `BestPlay`: median 2.99-3.06s, context expired 9/9, inferred-rack count 0/9; outside BestPlay ~0.07s median. Startup does not explain overshoot.
- M535 moved to a longer state (game0 turn9, five prior search-seat plays, immediately preceding five-tile play); still zero inferred racks in 9/9, failing preregistered >=8/9 gate. Integrity audits pass. This does not show whether RangeFinder was rejected in preparation, errored, returned empty, or telemetry is incomplete. Do not call it an inference-quality result.

## Artifacts

- M530-M531 source/results and external notes under `ai-vault-scrabble/AI_Vault/experiments/`.
- M532-M533 budget helper sources under `mitsake/cmd/macondo-cgp-bot-v0.13.9-budgeted/`; results and audits under experiments.
- M534 isolated instrumented source `mitsake/cmd/macondo-cgp-bot-v0.13.9-instrumented/`, runner `mitsake/scripts/m534_macondo_internal_timing.py`, freeze/raw/audit/report.
- M535 selector/runner `mitsake/scripts/m535_later_state_inference_budget_feasibility.py`, prereg, freeze/raw/audit/report.

## Exact continuation

1. Read current constraints, AGENT_CURRENT and M535 report.
2. Preregister M536 to instrument the pinned Macondo v0.13.9 RangeFinder execution itself in an isolated fork/helper: capture `PrepareFinder` error, `Infer` error, `InferElapsed()`, `SimCount()`, posterior rack count/complete flag, supplied inference budget, and BestPlay timing.
3. Reproduce on the frozen M535 later state and one additional deterministically selected opened-trace state only if the preregistration allows it. Keep 3s decision context, fixed seed/thread, no new competitive seed.
4. Confirm the helper enters inference and identify whether the zero posterior is a preparation failure, runtime error, budget exhaustion, or legitimate empty posterior. Fix only instrumentation defects or propose a new bounded configuration in a new preregistration.
5. Do not run a strength panel, change opponent ranking, or alter defaults/champion/EX-182 until inference execution and phase-tail timing are proven.

Verification: M534 Go parser/unit tests passed (`go test ./...`), Python `py_compile` passed, isolated CGO=1 build passed. M535 runner `py_compile` passed; all nine calls completed.
