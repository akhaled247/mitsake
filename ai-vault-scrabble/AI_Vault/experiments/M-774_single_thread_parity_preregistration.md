# M774 preregistration: single-thread helper parity and CPU watchdog

**Status:** preregistered before M774 runner implementation or collection.  
**Family:** measurement infrastructure; no playing-mechanism streak effect.  
**Purpose:** diagnose M773's trace-on/off SIMMING output mismatch and exercise the CPU watchdog that M773 never reached.

## Prior evidence

M772's five multi-thread fixture pairs matched, but that experiment breached its 30-second aggregate CPU cap and is resource-invalid. M773 preregistered fresh multi-thread output parity and stopped at its first fixture: exit status/stderr matched, but parsed move and stdout differed. The direct trace was valid (27.4375 CPU seconds; 180-second limit did not fire). Its busy-loop and timeout controls did not run. Pinned Macondo source defaults SIMMING to `runtime.NumCPU()` threads and derives separate RNG streams per simulation thread; scheduling-dependent outcomes are a plausible, unverified explanation.

## Hypotheses

**H1:** with `MACONDO_BOT_SIM_THREADS=1`, identical deterministic helper seed, CGP, binary and helper-visible environment produce repeatable output across two trace-off calls and one trace-on call. This distinguishes single-thread call-path semantics from multi-thread scheduling variation.

**H2:** the retained-handle CPU watchdog terminates a busy-loop helper near its 0.25-second process-CPU cap, records final lifecycle/CPU data, and leaves no child running.

**Alternative:** output still differs in single-thread mode, indicating a real env/launch/semantic difference or remaining nondeterminism; or the watchdog misses the limit, overshoots, or leaves a child alive.

## Frozen fixtures and treatment

Use two synthetic empty-board NWL23 CGPs with distinct racks (`HAAELRN` and `AEIRST?`). For each, run two trace-off and one trace-on SIMMING calls. Set `MACONDO_BOT_SIM_THREADS=1`, fixed master seed, pinned Macondo v0.13.9 helper and data, and identical 35-second wall timeout. Trace-on process CPU limit is 30 seconds. Record all parsed plays, stdout/stderr digests, return status, sanitized helper-visible environment digests, command/cwd equality, and direct trace rows. Environment digest excludes only the per-call temporary `CGP_FILE` path; CGP contents themselves are fixed by the preregistration.

Run one Python busy-loop helper with direct CPU limit 0.25 seconds and a 10-second wall ceiling. Require termination with final CPU between 0.20 and 0.60 seconds and no live PID. Run paired traced/untraced 0.2-second sleeper timeout controls and require `TimeoutExpired` parity.

## Acceptance and resource limits

Pass H1 only if each fixture's two trace-off outputs agree and the trace-on result matches the same parsed play, stdout/stderr hashes and return code; effective command, cwd and sanitized environment digests must agree. Pass H2 only if the busy-loop cap fires, direct CPU is 0.20-0.60 seconds, lifecycle data are valid and PID is gone. Timeout parity and complete one-record-per-traced-call are mandatory. All source freezes must verify.

At most six Macondo helper calls, each at most 30 CPU seconds trace-on and 35 seconds wall; at most 60 trace-on aggregate CPU seconds. Total wall cap 240 seconds. Any mismatch or cap breach stops collection, preserves artifacts, and invalidates the relevant hypothesis. No retries, no official seeds, no M770 outcome access. This is not a competitive-strength result.

## Reproduction and source basis

Implementation target: `mitsake/scrabble_engine/macondo_client.py`; runner and exact command will be frozen before calls. Pinned Macondo v0.13.9 source in `.tools/macondo-src/montecarlo/montecarlo.go` derives one RNG per thread using game seed, turn and thread index; `Simmer.Init` defaults thread count to `runtime.NumCPU()`. This supports the scheduling explanation as a hypothesis, not a confirmed cause. API reference: Microsoft `GetProcessTimes`; no external code copied.

Official next unused Macondo seed remains 20297304; M770's block 20297272-20297303 is retired.

