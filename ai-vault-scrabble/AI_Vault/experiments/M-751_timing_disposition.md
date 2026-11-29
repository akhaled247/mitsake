# M751 timing baseline disposition

**Date:** 2026-11-20. **Classification:** timing/instrumentation feasibility; no strength inference. **Status:** completed, local fixture frame retired.

## Result

Four reachable NWL23 public positions were created from local deterministic games after four Greedy plies. Both programs received the same acting rack, board, scores, and bag count; Macondo CGP hid the opponent rack. Every returned Mitsake and Macondo move applied legally to a copy of the full game state. All four helper calls exited successfully.

| Measure | Mitsake current defaults | Macondo v0.13.9 SIMMING |
|---|---:|---:|
| Worker policy | 1 serial Mitsake worker | 16 expected (`runtime.NumCPU`; observed host logical CPUs = 16) |
| Decision wall | 12 warmed calls; median 0.156 s, max 0.219 s | 4 one-shot helper calls; median 5.481 s, range 3.583–7.868 s |
| Process CPU | 12 warmed calls; median 0.141 s, max 0.203 s | 4 helper calls; median 73.711 s, range 46.844–109.531 s |
| Startup / loading | Native/Python initialization excluded by one unmeasured warmup | Included in helper wall time |
| Legal action | 12/12 valid; same root produced occasional different actions due fresh rack samples | 4/4 valid |

These timings expose a major compute-budget mismatch: the reference spends roughly 16 CPU workers per turn while Mitsake's current search is serial. The observed wall-time gap does not establish relative strength, equal-compute performance, whole-game thinking time, or the desired efficiency claim. The cohort is too small to estimate tails; it also contains no game outcomes. No timing threshold was selected from these observations.

## Instrumentation finding

Mitsake `SearchStats.root_legal_moves` was zero in all 12 warmed rows even though the selected actions were legal. This field is not populated on the current native search path. Treat it as a telemetry defect; do not interpret zero as an empty move list. The frozen M751 code is preserved. Repair telemetry before the next timing cohort.

The source predicts 16 Macondo simulation threads, and the helper process CPU time was recorded. The exact number of simultaneously active Go workers was not instrumented; `runtime.NumCPU()` plus the 16 logical CPUs is a source-derived configured count, not a thread trace. Macondo decision CPU varied by position. No per-game CPU or time distribution is available.

## Disposition and artifacts

- Result JSON: `M-751_timing_results.json`, SHA-256 `86f0d19c8ec29c80a79f1bcda456aec4ae5f133738cb27e7521664f242a1b613`.
- Preregistration: `M-751_shared_position_timing_preregistration.md`.
- One-shot code: `mitsake/scripts/m751_shared_position_timing.py`, SHA-256 `e773176dc744f009533ed7b9654629937548a50cd1b8daad9680992286961329`.
- Four local fixture seeds 7510001–7510004 are retired. No official Macondo target seed was used; next fresh official seed remains 20297180.
- No production behavior, champion default, ladder, or benchmark threshold changed.

## Next work

1. Repair and validate Mitsake native root candidate-count telemetry.
2. Establish worker-matched decision and full-game time/CPU accounting without changing either search policy; separate startup, child/helper CPU, and engine CPU.
3. Build a preregistered, seat-swapped exploratory SIMMING screen with per-game fault containment. The integration candidate should address the demonstrated compute-allocation mismatch and use fresh seeds.
