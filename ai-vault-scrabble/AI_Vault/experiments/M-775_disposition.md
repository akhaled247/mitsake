# M775 disposition: native CPU watchdog control

**Status: PASS.** This validates the per-helper watchdog mechanism in isolation; it is not a Scrabble strength result.

The frozen Rust spinner reached 0.265625 seconds direct process CPU. The watchdog fired, the process exited nonzero as expected, direct creation/exit/CPU fields were present, and PID 5984 was no longer live. The paired traced/untraced sleeper controls both raised `subprocess.TimeoutExpired` for the same command and 0.2-second timeout; the traced record marked timeout true and CPU-cap false. Total runtime was 0.807 seconds. All five source hashes matched. No Macondo helper, game, or seed was used.

This resolves M774's failed Python control: that process consumed only 0.046875 CPU seconds and was not CPU-bound. The Windows `GetProcessTimes` polling watchdog itself now has direct native CPU-bound evidence. It remains diagnostic-only and opt-in. Continue with direct helper records in the fresh M752 confirmation; do not modify champion/defaults.

Reproduction is frozen in `M-775_source_freeze.json`. Raw artifacts: `M-775_measurements.json`, `M-775-spinner.jsonl`, `M-775-timeout-0.jsonl`, and `M-775-timeout-1.jsonl`. Do not rerun over them.
