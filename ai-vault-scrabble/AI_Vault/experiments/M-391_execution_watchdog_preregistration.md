# M-391 ? hard-timeout and evaluator-tail feasibility probe

## Question

M-390 hit its two-hour cap after three root timeouts, but it records no per-call timing. Python deadline checks occur between native calls and cannot interrupt a blocked PyO3 call. M-391 tests a killable subprocess boundary and sparse call telemetry before another algorithm comparison.

## Frozen procedure

Use eligible public roots 4?13 from the M-386 trace, in order. These were not started by M-390. Verify the exact trace/audit hashes and M-310 integrity status. Run the frozen M-390 protected-incumbent computation in a fresh subprocess for each root, with a hard 120-second parent timeout and a 5-second kill/reap bound. Never retry a root. Cap the complete probe at 40 minutes.

The child runs the 12-core/8-challenger protected schedule (96 discovery calls) and the 64-world holdout over 48 candidates (3,072 calls). It writes a heartbeat every 64 completed calls with PID, monotonic elapsed time, and last-call duration. It must discard move values, choices, regrets, and game scores; only completion counts and timing summaries are returned. This probe does not evaluate algorithm quality.

## Acceptance and falsification

Execution feasibility passes if at least 8 of 10 subprocesses finish the registered call schedule, and a timed-out child is killed/reaped within five seconds so later roots proceed. Any provenance, privacy, legality, finite-value, or budget issue invalidates the probe. Fewer than eight complete workers or an unenforceable timeout falsifies this execution setup. No confidence interval or strength claim is registered.

## Inputs and limits

Only the public M-386 turn trace, the M-310 integrity audit, frozen code, NWL23, and the release extension are inputs. M-389/M-390 root results/progress, opponent racks, future draws, and game outcomes are forbidden. Roots 4?13 are reused development states, not independent confirmation. A successful watchdog does not validate the protected-incumbent algorithm. Any further mechanism evaluation needs a separate preregistration.

## Freeze

Freeze the parent, worker, focused tests, M-390 algorithm, M-388 candidate helper, native extension/source, NWL23, source trace/audit hashes, and this protocol before evaluator calls.
