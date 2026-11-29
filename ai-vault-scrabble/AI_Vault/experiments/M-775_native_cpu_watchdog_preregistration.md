# M775 preregistration: native CPU watchdog control

**Status:** preregistered before source/binary freeze and execution.  
**Family:** measurement infrastructure; no playing-mechanism streak effect.  
**Purpose:** isolate M774's failed CPU-load control and establish whether the retained-handle CPU watchdog actually terminates a CPU-bound child.

## Prior evidence

M772 telemetry produced 303.25 CPU seconds and failed its 30-second aggregate bound; its runner omitted enforcement. M773 added a per-helper CPU monitor but stopped before control tests after an output mismatch. M774 exact trace-off/on repeatability passed on two one-thread synthetic openings; its Python busy-loop consumed only 0.046875 CPU seconds over 10.019 seconds wall, so the 0.25-second CPU cap did not trigger. The sleeper timeout controls also did not run. These results do not establish watchdog behavior.

## Hypothesis and method

**H1:** a native Rust process executing an unbounded spin loop will cross a 0.25-second process-CPU cap; `_run_traced_helper` will terminate it, emit exactly one direct lifecycle/CPU trace, report `cpu_limit_fired=true`, and leave no live PID. Require final CPU in [0.20, 0.60] seconds.

**H2:** with a separate sleeping child and a 0.2-second timeout, traced and untraced paths both raise `subprocess.TimeoutExpired`; traced output records `timed_out=true`, `cpu_limit_fired=false`, and valid process times.

## Frozen implementation and limits

Compile a tiny Rust spinner with optimization before source freeze. The runner launches exactly one spinner under the 0.25-second CPU cap and a 3-second wall timeout. It then runs one untraced and one traced Python sleeper (5-second sleep, 0.2-second timeout, 30-second nonbinding CPU cap). Compare exception type, command, and timeout values. No Macondo helper, CGP fixture, seed, or M770 outcome is used.

Pass requires complete direct records, cap firing and CPU interval, spinner PID gone, timeout parity, verified frozen hashes, and total wall under 30 seconds. Any failure is recorded; no retries. The CPU watchdog itself is considered a mechanism-level success only on the native spinner, not inferred from the Python control.

## Reproduction

Freeze runner, Rust source/binary and `macondo_client.py` under `M-775_source_freeze.json`. Execute once from `mitsake/` with explicit `--execute`; preserve raw trace/result in the vault. Microsoft `GetProcessTimes` is the primary process-time API source. M770 seed block remains retired and next fresh official seed remains 20297304.
