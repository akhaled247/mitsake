# M1246 protocol amendment 02

Registered before any moves or outcomes. Amendment 01 retry01 failed before any decision: Windows selected `macondo.exe` (the shell) as the SIU process because the panel's default executable resolver does not choose the bundled Zig engine. The seed schedule exposed `20302411–20302510`; that block is `INVOKED_RETIRED` and will not be reused. A direct seedless SIU 0.3 startup check against the pinned `macondo-zig.exe` now passes.

Fix the durable launcher to pass the pinned `unpacked/macondo-zig.exe` explicitly. Keep all M1246 matchup settings, metrics, audit checks, and statistical gates unchanged. Use fresh block `20302511–20302610` and output namespace `M1246_retry02`. Freeze corrected inputs before invocation. Any failed arm retires its block and permits no strength inference.
