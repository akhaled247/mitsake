# M841 preregistration amendment 01: allow child startup before timeout

**Date:** 2026-11-22, before source freeze and before the registered CLI controls.

The first focused test used a 150ms deadline and killed the Python child before its flushed start marker reached the output file. This exposed a cold-start/flush confound in the synthetic control, not a supervisor-cleanup failure. Preserve the original preregistration unchanged; amend the blocked-child deadline from 250ms to **1.0s**, keeping the same 10-second child sleep, durable marker requirement, <=2s total supervisor wall, timeout classification, and child-reaping gates. The larger allowance gives this Windows host time to launch the child while still requiring hard preemption long before its completion. No algorithm, game, seed, strength threshold, or champion criterion changes. No M841 episode/frame or formal preflight result has been produced.
