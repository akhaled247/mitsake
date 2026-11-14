# M606 preregistration: bounded Macondo inference helper feasibility

**Class:** fixed-position implementation and compute-feasibility check; no strength inference. **Date:** 2026-11-14.

## Hypothesis

The pinned Macondo v0.13.9 `SIMMING_INFER_BOT` can run with reproducible bounded leaf budgets when its existing `BotConfig` controls are exposed in an isolated helper. Explicit controls should leave ordinary `SIMMING_BOT` output unchanged when unset and expose enough timing and posterior-count telemetry to distinguish completed inference from a timed-out move search.

## Frozen implementation and inputs

- Copy the existing `.tools/macondo-cgp-bot-v0.13.9` helper source into a new, isolated tracked source directory and build a distinct executable. Do not edit or replace either the existing helper source or executable.
- Add opt-in environment controls mapping one-to-one to v0.13.9 `BotConfig`: inference leaf budget, mini-simulation iterations, exhaustive-enumeration threshold, and tau. Add inference wall-time only as an optional diagnostic fallback when leaf budget is zero. Reject malformed or nonpositive supplied values. With all controls unset, the config remains zero-valued as before.
- Emit a single `METRICS` record with helper elapsed time, context error, `LastInferenceCount()`, bot code, and effective inference settings. Do not modify Macondo module-cache code.
- Use only the deterministic M531 development CGP (M530 seed 20269678, game 0, turn 5; CGP SHA-256 `cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e`). This is already-opened diagnostic data, not a competitive seed.
- Pin Macondo v0.13.9 data, ONNX runtime environment, helper seed, one simulation thread, and a 6-second decision context. Use a 12-second outer process timeout and a 240-second total cap.

## Procedure and gates

1. Build the copied source as a separate CGO-enabled executable. Freeze source, module files, fixed CGP provenance, data/helper inputs, compiler/build metadata, and this preregistration before running probes.
2. Run original and isolated helpers as `SIMMING_BOT` three times each with inference variables unset. Gate: all six return successfully and each isolated move matches the corresponding original-helper move. This checks that the opt-in path leaves ordinary behavior intact.
3. Run `SIMMING_INFER_BOT` for budgets 50, 100, and 200 leaves, with 200 mini-sim iterations, enumeration threshold 1, tau 0.05, and three repeats per budget. Use identical helper seed and all other settings. Record process and internal BestPlay time, return/timeout, context expiry, inferred rack count, action, settings, and hashes. No retries or replacement positions.
4. Feasibility gate: at least 8/9 calls return a play before the 12-second outer cap and at least 8/9 report a nonempty inferred-rack set (`LastInferenceCount() > 0`). Record the 6-second decision-context deadline separately; a returned fallback after deadline is not a completed within-deadline decision.
5. Select no budget as “compute matched” unless its repeated timing distribution and deadline behavior support that claim. This fixed-position probe cannot establish opponent strength. Any fresh multi-opponent comparison requires a separate preregistration, fresh reserved seeds, frozen equal compute budgets, and the authoritative court.

## Falsification and disposition

The hypothesis fails if unset-control parity fails, bounded inference does not yield nonempty posterior support, or repeated runtime does not fit the registered decision/process budget. Such failure does not establish that Macondo inference is weak; it means this helper/configuration is not yet a defensible compute-matched opponent. Preserve all rows and diagnose source/runtime behavior before another probe. No production default, champion, ladder, benchmark threshold, or seed ledger changes are authorized by this feasibility study.
