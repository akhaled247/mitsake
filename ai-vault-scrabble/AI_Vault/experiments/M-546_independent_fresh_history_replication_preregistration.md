# M546 preregistration: independent fresh-history posterior replication

**Date:** 2026-11-13. **Class:** independent mechanism replication cohort; not playing-strength confirmation.

## Hypothesis

M545's 5/5 positive true-leave LiftBits will replicate directionally on a larger independently seeded public-history cohort using the same first-eligible-per-game selector and the same context-bound Macondo inference mechanism. The 3-second clock feasibility concern remains an explicit secondary outcome.

## Frozen collection

- Reserve ten fresh NWL23 seeds 20269708-20269717; one EX-182 game/seed versus Macondo v0.13.9 `SIMMING_BOT`. Use exactly M530/M544 collection settings, one simulation thread, explicit NWL23, identical cgo helper binary, and a unique M546 master seed. No retries/replacements/pooling; 3600s hard cap.
- Freeze preregistration, collector, panel/engine code/native binary, helper/runtime/data and seed ledger before collection. Verify all hashes and launch only in the same fail-fast process.
- After completion, exact-replay panel and traces. Then freeze an unchanged copy of the M545 first-eligible selector and inference protocol. Select the first qualifying state per game; no outcome-based selection. One inference call per qualifying game, budget10, context-bound helper, 3s decision context.

## Gates

Collection requires 10/10 terminal games, no truncations/helper failures/decision overruns and exact replay. Inference mechanism replication requires >=8 eligible states with exact parity and inference attempt, no process timeout, and positive true-leave LiftBits in >=70% of eligible states. Report clock overruns and uncertainty descriptively; this small fixed-state posterior test cannot establish action-value or playing strength. No promotion/default changes. Next seed after reservation: 20269718.
