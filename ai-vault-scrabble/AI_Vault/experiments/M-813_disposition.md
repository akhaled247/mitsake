# M813 disposition: POSIX helper telemetry passed synthetic validation

**Outcome:** all preregistered Linux and Windows synthetic checks passed after correcting two test-fixture issues. Infrastructure only: no Macondo asset, game, lexicon, match, seed, strategic inference, or promotion.

## Results

- Linux/WSL2, CPython 3.13.18: POSIX `wait4` path preserved deterministic stdout/stderr/return code and hashes; FILETIME-shaped lifecycle end was after start; per-child CPU matched `/usr/bin/time` within the registered 0.03-second tolerance.
- CPU watchdog: the 0.20-second cap fired and exact waited CPU was 0.222084 seconds; the process was reaped.
- Two concurrently bounded child processes had distinct PIDs and independently recorded 0.218295 and 0.207594 CPU seconds; both limits fired and both processes were reaped.
- Wall timeout: 0.20-second timeout killed/reaped the sleeper in 0.221571 seconds, wrote a trace, and raised `TimeoutExpired`.
- Nonzero exit: status 7 and both output hashes were recorded without telemetry error.
- Windows 11, CPython 3.13.14: unchanged `GetProcessTimes` path passed direct output parity, frozen M775 Rust-spinner CPU watchdog (0.218750 seconds under the same 0.20-second limit), and wall-timeout trace checks.
- Source hash freeze and detailed outputs are in `experiments/M-813_source_freeze.json` and `external_runs/M813/`.

## Test-fixture notes

An initial Linux CPU fixture printed a counter tied to scheduling; the deterministic-output check was separated from the CPU-accounting fixture, with no threshold change. An initial Windows Python busy-loop fixture exited before the CPU limit, so the already frozen M775 Rust spinner was used instead, with the registered CPU range unchanged. The final recorded runs pass all unchanged registered tolerances.

## Interpretation and limits

The Linux helper telemetry path is now implementable without Windows APIs or external Macondo processes. POSIX CPU totals are from per-PID `wait4` resource usage; Linux live CPU caps sample `/proc/<pid>/stat`. The Windows branch remains intact and passed its existing synthetic behavior checks. This does not validate a Macondo CGP game, process-tree accounting, actual panel wall/CPU totals on T4, or playing strength. No seed was reserved or used; champion and defaults unchanged.

## Next

Resolve whether the project's NASPA/NWL23 developer license covers ephemeral Colab processing before transferring NWL23 or derived Macondo lexicon assets. Continue with asset-free Macondo launch/runtime checks only. Official seed 20297485 remains unreserved until rights and the zero-game runtime preflight pass.
