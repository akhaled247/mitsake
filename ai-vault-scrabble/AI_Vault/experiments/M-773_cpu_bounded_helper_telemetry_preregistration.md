# M773 preregistration: CPU bounded direct helper telemetry

**Status:** preregistered before source changes or fixture collection.  
**Family:** measurement infrastructure; no family-streak effect.  
**Purpose:** repair M772's omitted resource enforcement, then validate direct helper identity/CPU records on fresh fixtures before returning to Macondo confirmation.

## Prior evidence and hypothesis

M771 observed all 450/450 fixture children, but did not produce any lifetime below 28.2 ms; it does not test the sub-10-ms miss hypothesis. Its sampler captured 80.6% of direct-handle CPU. M772's five trace-on SIMMING calls matched trace-off parsed plays, stdout/stderr hashes, and exit codes; timeout parity also passed. However, M772 summed 303.25 process CPU seconds against a frozen 30-second cap, and its runner failed to enforce that cap. Overall M772 is resource-invalid.

**H1:** an opt-in watchdog that polls the retained helper handle with `GetProcessTimes` can terminate a helper after a frozen per-process CPU limit, record the termination and final CPU, and leave ordinary trace-off behavior unchanged. Below the limit, trace-on and trace-off behavior will match on fresh fixtures.

**Alternative:** Windows process-time polling may be too coarse, `Popen.kill` may race with normal exit, or watchdog integration may change helper output/timeout behavior. The direct trace can still fail to map calls one-to-one.

## Frozen treatment and fixtures

Add opt-in env setting `MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC`; it is removed from the helper's environment. When set, a monitor polls the retained Popen handle every 20 ms and terminates the child once cumulative user+kernel CPU reaches the cap. The trace records whether the CPU cap fired and final direct CPU. No CPU monitor runs when the variable is absent. Existing trace-off `subprocess.run` remains untouched.

Use five fresh-to-M773 held-out NWL23 CGPs from `M-545_fixtures` (seeds 20269703-20269707), each once trace-off and once trace-on, paired on the exact CGP with deterministic helper seed. Use pinned Macondo v0.13.9 SIMMING helper/data. Trace-on per-process CPU limit is 180 seconds; each call wall timeout is 20 seconds. The M772 highest observed per-call CPU was 124.66 seconds, so 180 provides a prospective margin while bounding each traced process. Maximum 10 SIMMING calls, 903.0 trace-on CPU seconds, 240 seconds total wall; abort after any bound or integrity failure. No retries, no Macondo seeds, and no M770 outcome access.

Also run a frozen local busy-loop child under a 0.25-second CPU cap. Require watchdog termination and a final direct CPU record between 0.20 and 0.60 seconds, and verify the child PID is no longer running. This isolates watchdog operation from Macondo search.

## Outcomes and criteria

Pass only if all five fixture pairs match parsed plays, stdout/stderr hashes, and normal return status; each traced call has exactly one valid direct PID/lifecycle/CPU row; no cap fires on these fixtures; the busy-loop control is terminated and recorded within its fixed CPU interval; the timeout control preserves `subprocess.TimeoutExpired` behavior; frozen source hashes match; and all resource bounds hold.

Any fixture mismatch, missing row, unexpected cap, runaway child, or resource-bound breach fails/invalidate the registered run. Do not change thresholds after collection. This is a harness result, not strength evidence.

## Resource cap semantics

Each traced helper process has a hard CPU watchdog at 180 seconds. The monitor may overshoot by at most the 20-ms poll interval times available logical processors; acceptance requires observed CPU no higher than 180.60 seconds. Per-call wall timeout is 20 seconds. Five trace-on processes therefore have a 903.0-second aggregate acceptance ceiling (180.60 seconds per call); trace-off calls are bounded by five 20-second wall timeouts. The full serial runner has a 240-second wall timeout. Stop and preserve all raw artifacts on a bound hit.

## Reproduction and sources

Local code target: `mitsake/scrabble_engine/macondo_client.py::macondo_bot_play`. Primary API: [Microsoft GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes); process launch semantics: [Python subprocess](https://docs.python.org/3/library/subprocess.html). No external code is copied.

The exact runner command and input/source hashes will be frozen before fixture invocation. Seed 20297304 remains the next unused official seed; M770's 20297272-20297303 block stays retired.


