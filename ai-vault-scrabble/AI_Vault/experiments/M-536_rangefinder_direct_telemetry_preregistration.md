# M536 preregistration: direct Macondo RangeFinder telemetry

**Date:** 2026-11-13. **Class:** isolated source instrumentation and fixed-state mechanism diagnosis; no strength inference.

## Question

M534-M535 report zero inferred racks, but the public BotTurnPlayer API does not reveal whether rangefinder preparation failed, inference returned an error, or the posterior was empty. The pinned v0.13.9 RangeFinder already exposes `InferElapsed`, `SimCount`, and exhaustive leaf count. Add read-only telemetry at the existing call boundary and expose it from an isolated helper.

## Intervention

- Copy the exact Go module `github.com/domino14/macondo@v0.13.9` (tag commit `8a2a24b89445e52162b37ff850e2c1f944fca797`) to an isolated `.tools` source directory and add a local `replace` only in the M536 helper module.
- Instrument `eliteBestPlay` to capture whether preparation/inference were attempted, both returned errors, RangeFinder elapsed nanoseconds, SimCount, exhaustive total, posterior rack count, and Complete flag. Reset telemetry on each BestPlay call. Do not alter contexts, budgets, evaluation, control flow, or move selection.
- Use the frozen M532 early state and M535 later state; budgets 50/100/200; two repeats per state/budget; same fixed helper seed, one thread, 3s move context, 15s process timeout, 240s aggregate cap. No competitive seeds.
- Freeze the patch, helper source, binary, runtime, both CGPs, runner, and pinned source identity before calls. Preserve raw output.

## Measurements and interpretation

Report all 12 outcomes. Preparation errors identify rejected history/position conditions. Infer errors identify execution failure. Successful inference with zero leaves and nonzero SimCount indicates empty support after work; nonzero posterior counts directly verify inference execution. Compare budget input with SimCount descriptively; do not infer strength or tune the budget from these two fixtures.

Correctness gate: isolated helper tests/build pass, telemetry fields agree with existing `LastInferenceCount`, and all frozen hashes match. Any discrepancy or missing telemetry invalidates interpretation and requires a documented correction. No champion/default/EX-182 changes.
