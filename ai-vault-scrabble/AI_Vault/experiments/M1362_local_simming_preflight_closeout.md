# M1362 closeout — local SIMMING activation unavailable

**Disposition: preflight stop; no game or strength inference.** The repository's Macondo v0.13.8 CGP helper reached the local SIMMING initialization path but panicked before choosing a move because its package lacks `data/strategy/default/preendgame.json` and `winpct.csv`. Its pinned v0.13.8 module cache contains an empty preendgame table and a different win-probability table; no substitute assets were copied into the v0.13.8 package.

A local NWL23 KWG with SHA-256 `3E74AF981FDD974E107283F686DA0FE4B7EC84AD0D825D444330C338C33B91BA` was copied into the v1.0.8 data package, which already has strategy data. The existing helper could not be rebuilt against the cached v1.0.8 module: its v0.13.8 APIs (`Config.Load(nil)`, `BotConfig`, and `NewBotTurnPlayerFromGame`) were removed. No v1.0.8 BestPlay call was made. The two versions were not mixed for a competitive result.

No official or development match seed was invoked; no game outcome was opened. No source/default changed. The 16 requested stale paths were all absent at inspection, so none were deleted. The next supported strength route remains the existing Macondo Zig v1.0.8 `go auto` opponent. Reopening the ladder requires a version-matched local SIMMING adapter and complete authorized assets.

Evidence: local v0.13.8 helper stderr captured in the M1362 session; Go module cache API compile errors; local KWG hash above.
