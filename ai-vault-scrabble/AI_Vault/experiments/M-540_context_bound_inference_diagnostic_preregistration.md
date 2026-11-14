# M540 preregistration: bind inference cancellation to decision context

**Date:** 2026-11-13. **Class:** source-mechanism diagnostic on one opened state; not strength evidence.

## Hypothesis

Macondo v0.13.9's positive `InferenceBudget` branch creates inference with `context.WithCancel(context.Background())`, independent of the `BestPlay` deadline. This causes observed inference to continue after decision expiry. In an isolated source copy, deriving the inference context from `BestPlay`'s `ctx` should make inference stop at the parent deadline, preserve a bounded decision wall time, and report cancellation/incomplete posterior when the leaf budget cannot finish in time.

## Frozen procedure

- Use M539 fixture `seed20269678_game0` and its exact known true leave; no new seed or state selection.
- Treatment: change only the inference context parent from `context.Background()` to the existing `ctx` in a separate copy of the pinned telemetry module. Keep inference budget 10, seed, threads, lexicon, helper, and all other source identical.
- Run exactly once at decision deadlines 3, 6, and 12 seconds. Compare to the M539 3-second/background-parent observation, and record process wall, `BestPlay` duration/context status, inference duration/error/simulations, posterior completeness, and true-leave score. No retries.
- Validate exact history parity before each treatment call. Freeze source, fixtures, helper/runtime, preregistration, and runner before treatment. Hard cap 20s per call and 75s total.

## Falsification and interpretation

The mechanism prediction is falsified if the context-bound treatment still runs inference past its parent deadline or does not report deadline cancellation when the deadline arrives. A passing mechanism result establishes deadline propagation only; it does not show stronger choices or competitive benefit. This single reused position is diagnostic and remains discovery data. No production source/default, seed inventory, benchmark threshold, champion, or promotion decision may change.
