# M872 preregistration: reservation-bound experiment seed guard

**Primary family:** Runtime, correctness, measurement infrastructure. **Secondary:** experiment protocol. **Status:** seedless fixture test only; no games, game seeds, strength outcomes, default changes, or champion changes.

## Hypothesis

A runner-side reservation object loaded from a frozen stage-to-seed manifest can prevent stale or mismatched schedules from reaching game construction. It will reject schedule mismatch at startup and reject unauthorized, wrong-stage, duplicate, or exhausted seed dispatch before the injected game factory is called, while accepting each authorized unique `(stage, seed)` exactly once.

This is directly motivated by M871: its amended preregistration reserved 8712001-8712160, but the frozen source runner still used retired 8711001-8711160. M871 is closed invalid; none of its output may be used to test or tune this guard.

## Treatment and controls

Implement an isolated reservation/dispatch guard with an explicit manifest input, exact schedule comparison, and consumption tracking. Use an injected recording factory in tests. Positive control: matching manifest/schedule dispatches all authorized slots exactly once. Negative controls: stale schedule, out-of-range seed, wrong stage, duplicate slot, and exhausted slot each raise before the factory is called. Include a control showing the former hardcoded schedule differs from the M871-v02 manifest. No game logic or Scrabble position is created.

## Preregistered criteria

- Tier 1 pass only if all positive and negative controls behave exactly as specified and the recording factory count is zero on every rejection.
- Any rejected valid slot or any invalid slot reaching the factory falsifies the mechanism implementation; stop, preserve the failure, and do not repair/replay under M872.
- This result validates a guard primitive only. It does not certify existing runners unless each runner is separately integrated and frozen with it.
- No statistical test or game-seed block is applicable. Max runtime 60 seconds; no external assets/network.

## Procedure

Before implementation, freeze this preregistration. Implement only the isolated guard and focused tests. Freeze implementation, tests, interpreter version, and exact command before running the focused suite once. On mismatch or test failure, stop. No production defaults, M871 source, retired seed files, or historical artifacts are modified.
