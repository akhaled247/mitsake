# M1314 protocol amendment 01: smoke aggregation recovery

The first smoke used root seed `13114991` and completed all four registered root/policy continuation runs; every terminal action trace passed the replay checker. The script then exited during summary aggregation because one loop still used the four-world main constant instead of the one-world smoke setting. Its outputs are retained under `M1314_smoke_attempt01_*` and will not be overwritten or reanalyzed as main data.

Use the next unused registered smoke seed, `13114992` (then `13114993` only if it yields no eligible root), with the same one-root/one-world/four-trace smoke. The corrected summary loop uses the local world count. No main seed, root, continuation, or criterion changes; the smoke is excluded from the main pilot.
