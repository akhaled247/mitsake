# Checkpoint: M813 POSIX helper telemetry

M813 passed its registered synthetic instrumentation checks on WSL2 Linux CPython 3.13.18 and Windows 11 CPython 3.13.14. Linux per-child `wait4` CPU matched `/usr/bin/time` within 0.03s; the 0.20s CPU watchdog fired at 0.222084s, two concurrent children were isolated (0.218295s and 0.207594s), wall timeout killed/reaped in 0.221571s, and nonzero status/output hashes were preserved. Windows direct telemetry, CPU watchdog at 0.218750s using the frozen M775 Rust spinner, and timeout checks passed. Final output/result hashes are frozen in `experiments/M-813_source_freeze.json`.

No Macondo or lexicon asset, CGP game, match, seed, or strength result. M812 remains the source-only helper build pass; M811's accidental implicit Macondo module-data transfer and cleanup remain documented. Next resolve NWL23 cloud-use rights, then do an asset-free runtime launch/telemetry preflight. Seed 20297485 unreserved; M794 latest valid competition screen missed advancement; champion/defaults unchanged.

See `experiments/M-813_disposition.md` and `external_runs/M813/`.
