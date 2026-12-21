# M-984 clock-validation stop

**Disposition: CLOCK GATE FAILED / NO GAME / NO ENGINE RESULT.** The QPC implementation was not installed into a production or comparison helper. No M-984 smoke seed or official seed was reserved or invoked.

The source-backed probe used Go `1.27.2 windows/amd64`. Windows Go `runtime.nanotime1` reads `_INTERRUPT_TIME` and multiplies by 100. The host's QPC frequency was **10,000,000 Hz**, also **100 ns/tick**. In 100,000 tight-loop pairs, `time.Since` returned 0 in **99,999** pairs; QPC returned zero in **6,467** pairs. QPC was monotonic; its minimum positive difference was one 100 ns tick. Artifact and reproducible probe source: `M-984_clock_probe.json` and `mitsake/scripts/m984_clock_probe.go`.

The preregistered sleep calibration tolerance was ±2 ms over five 10 ms sleeps. One exploratory probe measured **51.4198 ms** (within tolerance); the changed-surface Go calibration test measured **53.12 ms** (3.12 ms high, outside tolerance). The registered requirement was for the repeated calibration brackets to satisfy the limit, so the gate failed. This is not evidence that QPC itself is inaccurate: Windows sleep scheduling is included in the observed interval. The QPC helper code and parser changes were scoped back out of the isolated M-984 worktree; the M-982/M-983 frozen source and result artifacts remain unchanged.

No BestPlay smoke or match ran under M-984. Smoke seed `98400001` remains unused; official `20300575–20300674` was not reserved. Do not relax M-984's gate or retry it. The clock results support a new prospective design that treats a zero 100 ns Go-clock delta as an interval `[0,100 ns)` and bounds game-total wall conservatively, rather than assuming QPC has finer resolution. M-983's retired block and criteria remain unchanged.
