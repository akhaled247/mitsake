# M774 disposition: single-thread parity and CPU watchdog

**Status:** single-thread parity passed on two synthetic opening positions; CPU-watchdog control did not exercise the cap, so watchdog and timeout criteria remain unverified. No strength result or Macondo seed.

## Parity result

For both empty-board NWL23 CGPs, two trace-off SIMMING calls agreed exactly, and the trace-on call matched parsed play and stdout/stderr hashes. Effective helper environment digests matched after excluding only the temporary CGP filename; helper command and cwd also matched. Single-thread trace-on CPU was 2.015625 and 2.0 seconds. Source hashes were frozen before calls.

This supports the hypothesis that M773's mismatch can arise from multi-thread SIMMING run-to-run behavior, since the same one-thread fixtures were repeatable. It does not prove that multithread scheduling caused M773's particular difference; only two synthetic opening states were tested.

## Watchdog control result

The planned Python `while True: pass` control did not consume CPU: its direct record showed only 0.046875 seconds CPU over 10.019 seconds wall. The 0.25-second CPU watchdog therefore did not fire, and the process was eventually killed by the 10-second wall timeout. The runner stopped at this failed control. The paired timeout controls after it were not run. This is a failed control fixture, not evidence that the watchdog works or fails on CPU-bound processes. No resource limit was exceeded; the 10-second wall bound contained the child.

## Next experiment

M775 should isolate the watchdog with a frozen native Rust busy-loop executable, avoiding interpreter startup/sleep ambiguity. Require direct process CPU to reach the 0.25-second cap, watchdog termination within the overshoot tolerance, final trace integrity, and no live PID. Test timeout parity separately in the same small run. Do not rerun M774 or alter its frozen artifacts. Once watchdog mechanics pass, repeat a modest single-thread parity check if needed, then use direct telemetry for the actual fresh Macondo confirmation. M770 seeds remain retired; next official seed remains 20297304.

## Artifacts

`M-774_source_freeze.json`, `M-774_measurements.json` is absent because the runner stopped before aggregate writing. Pair files `M-774-rack_HAAELRN.json` and `M-774-rack_AEIRST_blank.json` preserve parsed outputs and hashes. `M-774-cpu-watchdog.jsonl` preserves the ineffective Python control; the source freeze, preregistration, and runner are unchanged. Never rerun over these outputs.
