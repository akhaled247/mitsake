# M534 preregistration: Macondo inference helper internal timing

**Date:** 2026-11-13. **Class:** fixed-state instrumentation only; no strength inference.

## Question and hypothesis

M532 and M533 returned actions on the same fixed state but all budgeted process-wall measurements exceeded 3s. This diagnostic partitions total process wall from time inside `BotTurnPlayer.BestPlay`, records whether the supplied decision context is expired at return, and captures Macondo's inferred-rack count/details. Hypothesis: most excess wall is helper/process startup or pre-search setup, so `BestPlay` returns before its 3s context is exhausted. The alternative is that actual inference/search consumes nearly the full move context.

## Frozen procedure

- Create an isolated Macondo v0.13.9 helper variant that adds metrics only around the existing `BestPlay` call; report action, internal elapsed nanoseconds, `ctx.Err()` at return, `LastInferenceCount()`, and `BestPlayDetails()`. Preserve bot configuration and behavior.
- Use the exact M530/M532 diagnostic CGP (SHA-256 `cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e`), one thread, fixed M532 helper seed, 3s decision context, budgets 50/100/200, three sequential repeats per budget, 15s process timeout and 240s cap. No no-budget control is needed for this instrumentation question.
- Record end-to-end process wall and helper-internal BestPlay duration separately. Do not change or reinterpret the M532/M533 gates; M534 has no strength gate.
- Freeze source, executable, runtime, CGP, seed, and procedure before calls. No retries or new competitive seeds.

## Interpretation

If median process-wall minus BestPlay time exceeds 100ms and context is not expired on at least 8/9 calls, startup/setup overhead is material on this fixture. If internal time is near 3s or context is expired, inference/search work consumes the decision budget. Any outcome is diagnostic for this single state only and authorizes no strength claim or opponent ranking.
