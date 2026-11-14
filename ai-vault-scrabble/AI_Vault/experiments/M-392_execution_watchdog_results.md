# M-392 ? process-isolated watchdog feasibility results

## Disposition

**Watchdog feasibility passed.** Nine of ten workers completed normally with exact call accounting and timing artifacts. One root exceeded its 120-second cap; the parent killed and reaped it in 46 ms, then continued to the final root. This is a runtime result only; protected-incumbent quality was not evaluated.

## Timing

Across the nine completed roots, elapsed time averaged 63.8s (median 60.7s; range 51.8?89.1s). Each completed worker returned exactly 3,264 calls: 96 for each discovery arm and 3,072 holdout calls. The full 10-root probe took 712.0s.

The timed-out root was index 16. Its last heartbeat recorded 1,536 completed calls at 115.98s; the child was reaped after the hard kill in 0.046s. This confirms position-dependent runtime and shows why an in-process Python deadline was insufficient.

## Scope and interpretation

The parent and worker read only the M-386 public trace and M-310 integrity audit. Move values, selected actions, regrets, game outcomes, and opponent hidden racks were not persisted. The M-390 protected method was executed only to measure the workload. M-392 establishes that a process-level hard timeout can isolate a slow root and continue; it does not test whether protected scouting improves move quality.

## Artifacts

The frozen protocol, parent/worker, per-root event logs and timing JSON, progress journal, raw summary, and `M-392_execution_watchdog_analysis.json` are preserved. No game seeds were used.
