# M795 watchdog diagnosis: system standby consumed the arm wall budget

## Finding

The apparent watchdog/elapsed-time mismatch is explained by Windows Modern Standby. M795's adaptive arm ran while the laptop entered Modern Standby and was suspended. On wake, `QueryPerformanceCounter`-backed `time.perf_counter()` included the standby interval, so the registered 900-second wall watchdog correctly saw an expired arm and stopped it. The failure remains a valid resource/integrity stop under the frozen wall-clock rule; it is not an algorithm result and the seed block remains retired.

## Evidence

- Adaptive process record: `arm_wall_seconds=9898.2086`, with `arm_watchdog_timeout`, no panel, and 22 completed/covered Macondo helper calls.
- Cluster progress: `elapsed_seconds=10121.1056`; control completed before the adaptive arm.
- Adaptive completed helper processes span 145.93 seconds by both retained monotonic timestamps and FILETIME; summed helper wall is 139.71 seconds and helper CPU is 1903.38 seconds. Recorded search-decision wall totals 8.15 seconds, maximum 1.91 seconds. These traces do not account for the entire arm interval because they cover completed calls only.
- Control arm recorded 222.15 seconds, closely matching its helper monotonic span of 216.53 seconds, which is consistent with ordinary awake execution.
- Artifact timestamps place the adaptive stop output at 2026-11-21 09:25:08 local. Windows System events show Modern Standby entered at 06:45:34 local (after a lid event) and exited at 09:25:07, a 9,573-second interval. The system then entered sleep at 09:25:12 and resumed at 09:25:19.
- A bounded awake calibration showed `perf_counter`, `monotonic`, and wall-clock timers all measured a three-second sleep as approximately three seconds. Microsoft documents that QueryPerformanceCounter includes time spent in standby/hibernate: https://learn.microsoft.com/en-us/windows/win32/sysinfo/acquiring-high-resolution-time-stamps.

The recorded arm duration is consistent with the 9,573-second standby interval plus awake work before the watchdog returned control. The incomplete helper/turn trace cannot identify exactly which panel call was in flight when the machine entered standby. Do not infer a search hang or inspect game outcomes from this artifact.

## Experimental consequence

M795 remains an operational stop with no competitive outcome. Do not rerun or aggregate it. For a fresh replication, retain the preregistered wall-clock bounds and add a reversible Windows system-required execution-state request to the collector for the duration of the run. Record whether the request was accepted and released. This prevents idle-triggered sleep while the collector is active; it does not override a lid-close policy. If the machine enters standby anyway, count that real elapsed time under the frozen watchdog and stop at the first integrity failure.

The Windows request/release behavior must pass a seedless diagnostic before reserving any new seed. Use fresh seeds only after a new preregistration, source freeze, and exact zero-game preflight. M795 seeds 20297469-20297476 stay retired.
