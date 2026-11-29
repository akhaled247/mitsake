# M872 three-family slate after M871 protocol failure

**Decision date:** 2026-11-22. M871 is closed as invalid seed binding; no candidate outcomes are admissible. Family rotation is preserved: M872 selects Runtime/correctness infrastructure, distinct from the two consecutive Root-support experiments M869 and M871.

## Independent perspectives

- **First principles:** a seed is part of the treatment definition. If code can silently use a schedule other than the preregistered reservation, paired comparisons lose their experimental meaning. The schedule must be an explicit input and every game boundary must enforce it.
- **Adversarial critic:** M871 demonstrates a concrete counterexample: the preregistration reserved 8712xxx, while frozen source constants still generated the retired 8711xxx block. Hashes, passing tests, and completed games did not catch this semantic mismatch. Require fail-closed preflight before any game construction and an assertion at dispatch.
- **Cross-domain transfer:** treat the reservation like a capability/token in a transaction system: only the schedule manifest grants authority to invoke a seed, and each use consumes a unique `(stage, seed, arm)` slot. A runtime check is more reliable than comparing prose with constants.
- **Algorithm inventor:** move schedules out of source constants into a frozen manifest; parse/validate exact stage ranges at startup; bind each invocation to its stage and seed; reject unexpected, duplicate, or exhausted slots before calling `Game.new`.
- **Experimental scientist:** a seedless adversarial fixture can distinguish manifest-bound dispatch from the prior hardcoded design. A stale schedule must be rejected before the game factory is called; a matching schedule must pass; duplicate use, wrong-stage use, and out-of-range labels must fail closed. This tests mechanism only.
- **Performance engineer:** schedule validation is O(1) per game with a prebuilt set and negligible relative cost. No optimization is needed; correctness and auditable logs are the endpoints.

## Three candidate families

| Primary family | Candidate | Evidence and information value | Cost / risk |
|---|---|---|---|
| Runtime, correctness, measurement infrastructure | Explicit reservation manifest plus pre-`Game.new` seed guard | Directly addresses the observed M871 protocol breach; cheap fixture can prove prevention before more game data are authorized. | Low cost; does not improve playing strength directly. |
| Belief state and rack inference | Revisit opponent-action likelihood using calibrated, identifiable action models and exact physical-tile posterior | M840 showed weak policy-type identification in its chosen exchange pools; M844 stopped at worker acquisition. Could expose when behavioral inference is identifiable. | Medium/high fixture-design cost; no immediate guard against corrupted experiments. |
| Search structure and endgame solving | Exact public-bag/known-rack subsolver integration with transposition-aware boundary states | M816/M817 have bagless and parallel endgame groundwork; could improve late-game decisions. | Higher integration cost and correctness surface; needs verified state fixtures and later strength court. |

## Selection

Select the Runtime mechanism as a seedless Tier 1 infrastructure experiment. Expected information value is highest now because M871 exposed a concrete failure mode that can invalidate any subsequent result. This is a corrective research gate, not a playing-strength hypothesis and not permission to resume M871. It will not modify champion/defaults, evaluate candidate outcomes, reserve game seeds, or authorize a match. After it passes, the next substantive experiment must still use a non-Root mechanism and a fresh slate if the chosen hypothesis changes.

## Falsifiable mechanism claim

Given a frozen manifest `R` and a runner schedule `S`, the guard rejects `S != R` before any game factory invocation, rejects any seed/stage pair outside `R`, and rejects reuse of a consumed slot. For `S == R`, every authorized unique slot is accepted exactly once. Falsification: any invalid or duplicate dispatch reaches the factory, or any authorized slot is rejected.

No external code is copied. This is a local protocol mechanism inspired by capability-checked resource use; no strength inference is possible.
