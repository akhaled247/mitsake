# M606 fixture correction amendment

The first M606 probe was executed against the deterministic M531 CGP (SHA-256 `cbde549f48c708872d1c7e579e6b1ff5357b8d45727e328c437adfc710dbb60e`). That snapshot contains no move history, so `SIMMING_INFER_BOT` had no observations to infer from. The nine zero-rack counts are a fixture/setup result, not evidence about bounded inference. The original 15 rows and freeze are retained unchanged; do not pool or reinterpret them as an inference test.

Unset-control parity also missed its strict gate: five of six original/isolated play pairs matched, one did not. All six calls consumed approximately the full 6-second context and reported deadline expiry. The mismatch is preserved; no retries are allowed for that first block.

## Corrective fixed-state probe

Use the already-opened, history-aware M539 fixture `seed20269678_game0` with its exact CGP+GCG pair. Its GCG was previously verified against the public state, and M539 established that the history-aware helper actually reaches inference. This remains a development feasibility test on reused M530 data, not independent or strength evidence.

Build a second isolated helper from the tracked M539 history-aware source, adding only the existing v0.13.9 `InferenceMaxEnumeratedLeaves` control to its exposed settings. Preserve its history replay/parity checks, timing telemetry, and source/module/runtime lineage. Do not alter the existing M539 helper or the first M606 helper.

Run `SIMMING_INFER_BOT` at budgets 1, 5, and 10, three repeats each; fix mini-sim iterations at 200, enumeration threshold at 1, tau at 0.05, one thread, helper seed `2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be`, and a 3-second decision context. Use 12 seconds per process and 150 seconds total. Record exact history parity, inference elapsed time, mini-sims completed, posterior size/completeness, context expiry, move, and process wall.

Feasibility requires all nine history preflights to pass and at least 8/9 calls to return a nonempty posterior before the 12-second process cap. Decision-deadline expiry is reported separately and prevents describing the result as a clock-feasible setting. No strength claim, new seed use, or production change follows.

This amendment repairs a discovered input validity error. The changed fixture and smaller budgets are justified by M539’s prior timing results and the fixed 150-second cap; they do not reopen or replace the original failed block.
