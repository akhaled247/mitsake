# M1250 selective common-world preflight closeout

**Disposition:** `SEEDLESS_SMOKE_FAIL`; no official view-generation game was invoked. Official seeds `20302659–20302682` remain `RESERVED_NOT_INVOKED`.

The selective depth-one method compiled and its focused correctness/configuration set passed 11 tests. Its preregistered 12-position smoke measured treatment/control wall geomean 0.6323, with no strength inference. One baseline control position overran the 1,200 ms search budget (1,313.7 ms), completed zero of its 24 planned evaluations, and used the legal fallback. The preregistered all-12 no-fallback gate therefore failed. Action changes in this smoke are diagnostic only and are not used as strength evidence.

The failure exposed a mismatch between the 1,200 ms M1248 action-freeze budget and the 2,000 ms per-decision Macondo panel clock: root generation alone exceeded the shorter budget on one fixture. M1250 is closed before official invocation; the threshold and smoke cohort are unchanged. M1251 will use fresh smoke positions and the actual 2,000 ms decision budget for both arms, with fresh official seeds and the same registered work and strength gates.

Artifacts: `M1250_selective_common_world_confirmation_preregistration.md`, `M1250_smoke.json`, runner and focused test sources. No games or outcomes were produced.
