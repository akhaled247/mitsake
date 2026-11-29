# M813 preregistration: POSIX Macondo helper CPU and lifecycle telemetry

**Primary family:** Runtime, correctness, and measurement infrastructure. **Substantive family streak:** unchanged. Registered before changing helper process measurement. No game, lexicon, seed, or production-default changes.

## Hypothesis

The current `_run_traced_helper` is Windows-only because it reads a retained Windows process handle. A POSIX implementation using `wait4` can record exact per-child user/system CPU, invocation wall time, exit status, stdout/stderr hashes, and the existing 100-ns FILETIME-shaped lifecycle fields, while a Linux `/proc` monitor enforces the registered CPU limit without relying on an external Macondo binary. The Windows path remains byte-for-byte behaviorally unchanged.

## Baseline and treatment

- Baseline: `_run_traced_helper` on Windows, which uses `GetProcessTimes` and `Popen.communicate`.
- Treatment: POSIX-specific child wait/accounting using `os.wait4`, temporary-file output capture to avoid pipe deadlock, and `/proc/<pid>/stat` CPU sampling for the live Linux kill threshold.
- All measurements use synthetic child commands only. No Macondo CGP, lexicon, helper binary, game, or seed is allowed.

## Preregistered checks

1. Linux short-success child: stdout/stderr/return code and hashes match a direct untraced reference; wall and CPU are nonnegative; lifecycle end >= start; CPU agrees with `/usr/bin/time` within 0.03 CPU seconds on a deterministic CPU-bound child.
2. CPU watchdog: a deterministic busy-loop child is killed after a 0.20-second CPU budget; trace marks `cpu_limit_fired`; observed exact CPU is at least 0.15 and no greater than 0.60 seconds; process is reaped.
3. Wall timeout: sleeping child exceeds a 0.20-second wall timeout, is killed and reaped, and raises the same `TimeoutExpired` shape as the Windows branch while recording a trace.
4. Nonzero exit: trace records exit code and both output hashes without converting normal nonzero exit into a telemetry failure.
5. Windows focused tests continue to pass for direct telemetry, CPU cap, timeout, and deterministic output parity.

## Falsification and stop rules

Reject the POSIX mechanism if per-child CPU cannot be isolated from sibling subprocesses, if wait status is lost/double-reaped, if output differs, if CPU watchdog misses/overruns the frozen range, or if Windows behavior regresses. Do not loosen tolerances after observing results. If WSL lacks `wait4`/`/proc`, classify environment feasibility separately and validate on a permitted Linux runner before shipping. This validates instrumentation only, not end-to-end Macondo telemetry or competitive fairness.

## Resource and promotion

Bound every synthetic child to <3 seconds and use no GPU. Run focused local/WSL checks only. No panel or seed. Do not change production defaults or claim competitive advantage from passing these checks.
