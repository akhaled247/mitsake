# M1218 M742 native exact-reply feasibility retry

**Class: seedless correctness/performance feasibility; no strength inference.** Prior native-reply attempts M1216/M1217 failed before candidate execution due runner defects. This registration uses a corrected path and deep-copy API.

Use new development seed **12180001** (no prior occurrence), build a ten-ply deterministic max-score fixture, and compare full Python/native legal move identities, placements, blank flags, and scores on the first reply state. On exact parity, replace only reply enumeration with existing Rust `native_list_plays` and build/compile/solve the unchanged M742 tree within 120 seconds. Require finite arrays and primal/dual gap <=1e-8. Persist public digest and aggregate metrics only. Retire the seed on invocation. Failure or timeout closes this direct substitution path. No strength inference or match seeds.
