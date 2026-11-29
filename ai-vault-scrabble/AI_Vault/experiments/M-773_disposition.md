# M773 disposition: multi-thread fixture parity failure

**Status:** preregistered parity criterion failed at the first fixture; remaining fixtures and watchdog controls were not run. No Macondo seed or strength result. No resource bound was exceeded.

## Observed result

The first fresh NWL23 fixture (`seed20269703_game0.cgp`) completed trace-off and trace-on SIMMING calls with the same return code 0 and empty stderr. The direct trace contained a valid PID, create/exit FILETIMEs, and 27.4375 seconds of CPU over 2.301 seconds wall; the 180-second CPU cap did not fire. However, parsed plays differed and stdout hashes differed. Under the frozen criterion this fails parity, so the runner stopped as registered. The other four fixture pairs, the CPU watchdog busy-loop control, and timeout control were not launched. The raw per-pair and direct trace are `M-773-pair-0.json` and `M-773-call-0.jsonl`; no aggregate result JSON was written.

## Interpretation

This is an observed decision-output mismatch, not yet proof that direct telemetry changes Macondo's algorithm. The helper was run with the same derived seed, binary, CGP, and bot code, but Macondo's SIMMING defaults to `runtime.NumCPU()` threads. Its pinned source constructs a separate deterministic RNG stream per simulation thread; parallel task scheduling may change which work consumes each thread's stream. That is a plausible source of run-to-run output differences, but this one pair cannot distinguish ordinary multithread nondeterminism from a trace-path semantic difference. M772's five matching pairs do not resolve the anomaly.

Do not rerun the used fixture or change M773's result. M773 has not validated the CPU watchdog: its busy-loop and timeout controls were after the preregistered stop boundary and never executed.

## Next experiment

M774 should first compare two trace-off runs and one trace-on run per fresh fixture with Macondo `MACONDO_BOT_SIM_THREADS=1` and the same derived seed. This isolates subprocess-path semantics from parallel scheduling. Preserve every output/parsed move and the exact helper-visible nonsecret environment/config digest. Also run the CPU busy-loop cap and timeout controls. If single-thread parity passes, multi-thread exact output parity should not be used as an integrity requirement; a later multi-thread validation must instead establish identical invocation inputs, one direct record per helper call, legal parsed response, and stable aggregate behavior over repeated runs. No M770 seeds are reusable.
