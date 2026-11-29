# M772 preregistration: direct Macondo helper process telemetry

**Status:** preregistered before implementation and fixture collection.  
**Family:** benchmark measurement infrastructure. No strength-family advancement.  
**Purpose:** replace sampled process-tree identity/CPU attribution with direct telemetry at the `macondo_bot_play` launch boundary; establish semantic parity before fresh competitive confirmation.

## Evidence and mechanism

M770 stopped at its preregistered CPU-coverage gate: one seed's trace listed 23 Macondo helper calls while recursive process polling accounted for 22 processes. The specific mismatch cause is unknown and M770 outcomes remain unopened. M771's retained-handle fixture observed every process (450/450) but measured only 80.6% of direct-handle CPU in aggregate; assigned 1/5/10-ms execution produced actual lifetimes no shorter than 28.2 ms, so sub-10-ms miss risk remains untested. The current client launches each `macondo-cgp-bot` with `subprocess.run` in `macondo_client.macondo_bot_play`. A diagnostic-only opt-in path can retain that exact Popen handle and query native Windows `GetProcessTimes`, giving one direct record per helper invocation.

**H1:** per-invocation retained-handle telemetry will produce one complete identity and CPU record for every helper call, without changing helper-visible inputs, parsed plays, return codes, or timeout behavior. This removes process-tree discovery and sampled CPU as dependencies for M773's helper coverage gate.

**Alternatives:** telemetry may alter process semantics or output; Windows Popen's handle may not provide usable process times; an invocation can fail before telemetry is persisted; the M770 trace/call count mismatch may be upstream protocol accounting rather than sampling.

## Treatment and frozen test

Add an opt-in trace path, disabled unless an explicit environment variable names a JSONL destination. The ordinary code path remains the current `subprocess.run`. In trace mode, use `Popen`/`communicate` with equivalent argv, cwd, env, stdout/stderr capture, text decoding, timeout, kill-and-wait and return-code behavior. Before the Popen handle closes, record a monotonic invocation ID, PID, executable, process create/exit FILETIMEs, user/kernel CPU, wall duration, return code, and timeout/error status. Write one complete JSONL row atomically per invocation; telemetry write/query failure is a hard diagnostic failure, not silently ignored. Redact no fields needed for reproduction; do not store CGP contents or environment secrets.

Use the pinned Macondo v0.13.9 `macondo-cgp-bot.exe` and NWL23 data already present in the repository, plus the frozen public/sample CGP fixtures used by `test_macondo_cgp_bot.py`. Run each fixture once through trace-off and trace-on calls in paired order. Inputs, helper binary and data hashes are frozen. Compare returned play list exactly; for helper stdout/stderr compare byte-for-byte after the same text decoding; compare return status and parsed behavior. Separately exercise a deliberately short timeout with a controlled stub helper and require matching timeout exception type and child cleanup. Do not call full SIMMING, consume seeds, or inspect M770 outcomes in M772.

## Metrics and decision rules

Primary integrity: every trace-on successful invocation has exactly one JSONL row with the launched PID, valid create/exit times, nonnegative CPU and wall durations, and a normal exit; every trace row maps one-to-one to an invocation. Fixture calls pass only if trace-on and trace-off plays, stdout, stderr and status match exactly.

Timeout integrity: a frozen stub exceeds the configured timeout; both modes raise `subprocess.TimeoutExpired` with equivalent command/timeout fields and leave no child running after cleanup. No orphan is acceptable.

Pass M772 only if all frozen fixture and timeout comparisons pass and telemetry emits complete records. Any semantic mismatch or missing/invalid record fails the integration; diagnose without changing the frozen fixtures or criteria. No competitive or strength conclusion follows from this experiment.

## Controls, resources, and provenance

One serial run, no Macondo seeds, no retries, no M770 outcome access. The trace mode must be opt-in and production defaults remain unchanged. Keep helper binary, data, fixture, Python, source and runner hashes with the result. Max 120 seconds wall, 30 seconds helper CPU, 16 fixture invocations plus two timeout-stub calls. Refuse overwrite and require explicit `--execute` for the runner. The official next fresh seed is 20297304.

## Sources and reproduction

Local implementation target: `mitsake/scrabble_engine/macondo_client.py::macondo_bot_play`; helper call site: `macondo_match.py`. Primary API references: [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html), [Microsoft GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes). These specify API behavior; no external code is copied.

The exact command will be frozen with the runner and source hashes before fixture invocation. M771's separate disposition records why direct per-invocation telemetry is the next measurement step.


## Amendment 01 ? runner import-path correction

**Recorded before any M772 helper fixture was launched.** The first explicit runner invocation passed its source-freeze checks, then exited before fixture collection with `ModuleNotFoundError: scrabble_engine` because invoking a script by path did not put the Mitsake project directory on `sys.path`. No Macondo helper, timeout stub, or seed was launched; no measurement output was created. The original freeze is preserved as `M-772_source_freeze_pre_amendment01.json`.

Add the repository's `mitsake/` directory to the runner's import path before importing the client. No fixture, treatment, metric, acceptance rule, budget, or seed policy changes. Re-freeze the amended preregistration and runner, then execute exactly once.
