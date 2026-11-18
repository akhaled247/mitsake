# M722 preregistration amendment 01: aggregate call arithmetic

**Recorded:** 2026-11-17, before any M722 native value calls or target seed reservation. The seed-free root fixture has not yet been evaluated for numeric move values.

## Correction

The preregistration correctly assigns **4,800 discovery calls to each arm** and **256 validation calls total** (128 per selected action), but one sentence incorrectly states that the resulting total is 5,056 calls/root. The correct total is:

`4,800 broad + 4,800 shortlist + 128 broad validation + 128 shortlist validation = 9,856 calls/root`.

No arm budget, validation size, metric, gate, root eligibility rule, time/RSS cap, seed frame, or analysis rule changes. All implementation accounting and runtime checks must use 9,856 total calls/root. The original preregistration remains preserved; this amendment supersedes only its aggregate-call arithmetic sentence.

## Runtime implication

M721 measured 21.659s for 1,536 calls on a different fixture and workload; linear scaling would project roughly 139s for 9,856 calls, while M721's target-root p95 was 34.97s/1,536 calls, which would project above the 180s cap. Neither is a reliable predictor for the all-legal arm. M722 must run the complete 9,856-call workload once on the fixed seed-free fixture under the registered parent-enforced 180s/root cap. If it fails, stop M722 before reserving 7220201-7220500; do not reduce calls, widen the cap, or replace the fixture under this registration.

## Scope and provenance

The error was found by a pure synthetic call-count test before any M722 native evaluation. No M722 result values, candidate choices, or target roots have been inspected. Add this amendment to the M722 implementation freeze and reproduction record.
