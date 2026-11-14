# M532 deterministic Macondo inference-budget probe

**Status:** `BUDGETED_HELPER_GATE_FAILED`. Fixed-position helper feasibility only; no strength inference.

- Environment parser tests passed (absent controls preserve zero-value Macondo defaults; valid values parse; negative/NaN/Inf inputs reject). Isolated v0.13.9 helper compiled and built with `CGO_ENABLED=0` because no C compiler is available in the Windows environment.
- 52 frozen input hashes matched before evaluation. The selected M531 CGP was reused as preregistered; no competitive games or seeds were consumed.
- Three calls per setting, one thread, fixed helper seed, 3.0s move context. All calls returned a move; action agreement was at least 2/3 at each budget.
- No-budget median/max wall: 3.093/3.219s. Budget 50: 3.059/3.079s. Budget 100: 3.081/3.085s. Budget 200: 3.076/3.116s.
- The frozen timing gate required every budgeted helper call to finish within 3.000s. All nine were slightly over that threshold, so the gate failed. Budget 100 repeated one move 3/3; other groups repeated a move 2/3. Move differences are diagnostic only.

The process-wall metric includes Windows process startup and uses a CGO-disabled helper, so this result does not establish production-helper deadline behavior. The registered threshold is retained; it is not relaxed after seeing results. The helper controls and parser pass are preserved, but no fair strength comparison is authorized. A future experiment would need predeclared in-helper `BestPlay` timing and a fresh fixed public state, with the actual build mode included in the freeze. No Macondo inventory, engine default, champion, or EX-182 change.
