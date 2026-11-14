# M-395 ? watchdog feasibility passed

One fresh M-357 `macondo-simming` game completed under the frozen process-tree watchdog in 144.8 seconds (collector reported 140.3 seconds). The wrapper observed the `game 1/1` completion line, captured 24 public turn rows, and confirmed process reaping. Timeout kill/reap and progress-journal behavior passed focused synthetic tests.

This is collector feasibility only. No M-310 audit, root extraction, panel outcome inspection, algorithm inference, or strength claim was performed. Seed `20266939` is consumed and retired. M-394's 10-minute stall shows runtime varies by position, so the next fresh cohort will use a 1,200-second per-game watchdog and a four-hour total cap.

Artifacts: trace, progress journal, panel artifact (outcomes not analyzed), implementation freeze, and preregistration.
