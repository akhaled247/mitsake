# M1330 closeout — sole-feasible rollout skip

## Result

Both isolated out-of-cohort smoke roots passed exact action and post-decision RNG parity; both were sole-feasible and treatment completed zero rollout trials.

On 40 fresh public roots, 22 (55%) had static rank one as their sole score-feasible candidate. Every control completed all 24 independent rollout trials. Every control/treatment pair returned the same action and exact post-decision Python RNG state. Treatment completed zero trials on all 22 eligible roots and fell through to the ordinary 24-trial path on the other 18.

Eligible native calls saved a mean 75.79ms wall time (median 43.43ms) and 68.18ms process CPU. Mean full Python decision wall saving was 75.41ms. The 40-root pair screen took 7.13s. All hashes and aggregate rows are in the result JSON; no move identities or hidden information were persisted.

## Validation

The Rust release extension built successfully; focused selector, bridge, agent, and search-parity tests passed. `cargo test` passed (177 passed, 0 failed, 4 already ignored; 398s). Full Python and native pytest collection each stopped on the same 16 missing SciPy/psutil imports recorded against the frozen baseline in M1322; no changed-surface failures appeared. The retained route has exact targeted parity plus full Rust test coverage.

## Decision

**EXACT PARITY / OPT-IN PERFORMANCE GATE PASSED.** Keep the new fast path available behind `skip_sole_feasible_guard=True`; it remains disabled by default. This is a local root-latency result, not a whole-game strength result. Next register a fresh fair full-game measurement of paired game-total thinking time and action/RNG parity under the current 2,000ms per-decision clock before considering any default change. No champion default is promoted here.
