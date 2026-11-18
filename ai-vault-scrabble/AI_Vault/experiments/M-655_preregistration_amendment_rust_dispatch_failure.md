# M655 correctness amendment: Rust dispatch failure

## Discovery and disposition of the first run

The first M655 held-out run is **invalid for the preregistered mechanism**. Its `SearchAgent` used `isolated_trial_sampling=True`; source audit shows this makes `_rust_rollout_eligible()` false and dispatches to the Python fallback. The 20 decision rows consequently report `native_search_call_ms=0` and `depth2_cap_meter_elapsed_ms=0`. The first analyzer did not require Rust telemetry and incorrectly labeled the result gate a pass. Preserve its raw output and analysis as evidence of an evaluator failure; supersede, do not edit. The apparent 2.85x work ratio is not evidence for the registered Rust cap-meter hypothesis. Local held-out root seeds **65520006-65520010 are retired** and must not be reused.

## Corrective run and diversity exception

This is the research-diversity policy's correctness/protocol repair exception for completing or formally disposing an already registered experiment. The correction changes no algorithm, endpoint, budget, threshold, or expected direction. It only restores the registered Rust search path and requires source-level eligibility plus positive native/cap-meter telemetry for every decision. Because the first held-out roots and outputs were exposed, the rerun uses a wholly fresh local seed block **65520101-65520110**; 65520101-65520105 are development/integrity only and 65520106-65520110 are held-out. The substantive family streak remains Compute=2 after this corrected M655 disposition; the next substantive experiment must use a different family.

Disable isolated trial sampling, which is unsupported by the Rust path. To preserve deterministic arm pairing without relying on unsupported isolated sampling, instantiate a fresh agent for each root with the same derived seed in both arms; this also prevents extra treatment samples on one root from shifting the next root's RNG. Verify `_rust_rollout_eligible()` before each call, and require both `native_search_call_ms>0` and `depth2_cap_meter_elapsed_ms>0` in each raw decision row. If any fails, stop analysis and record protocol failure. Preserve the original 1.5x work threshold and 1,200/6,000ms credit/cap values.

No external Macondo seeds, match outcomes, or EX-182 data are used. Do not use the invalid first-run work ratio or move agreements to tune the retry. No product default or champion change.

## Native legal-root telemetry correction

The first corrected-run preflight then stopped on the first control root because `SearchStats.root_legal_moves` is not populated by the native bridge. This is not a legal-root failure: the frozen root audit already regenerated and counted legal NWL23 moves for every root. The evaluator wrote no raw panel or summary and did not inspect that decision's move/trial values. Remove only the redundant `stats.root_legal_moves` check; retain the frozen-root legality audit, Rust eligibility assertion, and positive native-call/cap-meter telemetry requirements. Preserve this failed launch. Because it yielded no usable outcome record and did not alter the cohort or thresholds, continue with the same frozen roots under a new v2 implementation/root freeze; this is a correctness repair, not an outcome-driven rerun.
