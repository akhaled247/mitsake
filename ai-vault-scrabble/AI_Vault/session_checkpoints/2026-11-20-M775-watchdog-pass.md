# Checkpoint: M775 watchdog pass, fresh confirmation next

Active owner mission: `docs/plan/mitsake-integration-efficiency-mission.md`, target reproducible strength and lower per-game decision wall against pinned Macondo v0.13.9 SIMMING. Current M752 package stays opt-in; no champion/default change. No commits/pushes. User requested only major chat updates.

M770 stopped after 26 valid clusters because 22 process-tree helper PIDs were observed for 23 turn-trace calls at seed 20297298. Do not inspect its game outcomes. Retire all seeds 20297272-20297303; next official seed 20297304.

Instrumentation evidence:
- M771: 450/450 direct child identities; actual lifetime minimum 28.2ms, so sub-10ms miss mechanism untested; poll CPU captured 80.6% of direct handle CPU.
- M772: 5 multi-thread parity pairs passed, but 303.25 CPU seconds breached frozen 30s aggregate cap and runner omitted enforcement; resource-invalid.
- M773: one multithread output mismatch, same exit status; cause unresolved. Do not rerun.
- M774: two synthetic single-thread NWL23 openings had repeatable off/off/on outputs and matching helper env; Python CPU control was not actually CPU-bound; do not rerun.
- M775: native Rust spinner reached 0.265625s direct CPU and watchdog terminated it; no PID remained. Traced/untraced timeout controls matched. PASS; watchdog primitive validated.

Next action: preregister M776, a fresh 32-cluster/64-game seat-swapped confirmation of the exact M752 16-worker Mitsake package against pinned Macondo v0.13.9 SIMMING, instrumented with direct helper records. Preserve M770 strength/efficiency thresholds, n>=28 criterion, serial execution, and no-interim-outcome rule. New official seeds 20297304-20297335; reserve and validate them before source freeze/invocation. Verify one direct helper trace per `macondo-simming` turn, process lifecycle, helper CPU and legal/full panels. Exact multi-thread move parity is not a gate; M773/M774 show that stochastic parallel scheduling complicates it. If any integrity cluster fails, stop before outcome analysis and retire the entire block. Aggregate only once after scheduled completion or registered stop.

M775 source/result artifacts are in `experiments/`; reproduction command is encoded in source freeze. Continue from current task routing and current dirty worktree.
