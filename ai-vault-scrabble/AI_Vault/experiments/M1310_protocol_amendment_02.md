# M1310 protocol amendment 02

**Before any game started:** the corrected interpreter launched the EX-043 runner, which exited during configuration validation with `SIU panels require an explicit --opponent-version fingerprint`. No Macondo process, game, panel JSON, or outcome was produced. Seed 20302944 is retired. The already observed M1295 pinned fingerprint is `macondo-zig-v1.0.8+NWL23`; add it explicitly to the smoke and main commands. No other settings or criteria change. Use new smoke cluster 20302945; the reserved main block 20302936-20302943 remains uninvoked.
