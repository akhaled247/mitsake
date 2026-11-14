# M535 later-state inference budget feasibility

**Status:** POSTERIOR EXECUTION GATE FAILED. Opened-trace fixed-state diagnostic only; no strength inference.

- Deterministic selection chose seed 20269678, game 0, turn 9: five search-seat plays, bag 47, preceding search play used five tiles. Reconstructed CGP SHA-256 `d818b7779b9de8b769b69525d5874a2f2e69ec84ac921a17f7d99578ededacf2`.
- Nine frozen calls (budgets 50/100/200 x three repeats) completed. `LastInferenceCount()` was zero in 9/9; registered gate required at least 8/9 nonzero. Gate failed. All nine move contexts expired at return and internal BestPlay time was 2.988-3.055s.
- The deeper public history and non-bingo previous move did not produce a posterior. This does not yet distinguish inference preparation failure, an inference run that returns an empty set, or a telemetry API limitation. Do not tune budget settings against these outputs or launch a strength panel.
- All nine frozen input hashes matched; no benchmark seeds or current-state defaults/champion/EX-182 criteria were changed.

Next: instrument the pinned Macondo v0.13.9 rangefinder path itself to record `PrepareFinder` error, `Infer` error, `InferElapsed`, `SimCount`, and posterior length. Determine whether the rangefinder is entered and doing work before any new hypothesis about inference strength.
