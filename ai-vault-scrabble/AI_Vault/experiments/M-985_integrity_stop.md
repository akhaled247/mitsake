# M-985 external-panel integrity stop

## Result

The official replacement block `20300675–20300774` was invoked once after the passing full-game smoke `98500001`, zero-hit exact collision scan, and amended freeze check. The launcher ran for **10,330.24 seconds** and exited **1**. It wrote **1,719** sequential helper-trace records and a terminal process status; the panel produced **no results JSON**. Native and helper hashes matched their frozen values after exit. The outcome-blind audit is **FAIL** because the official panel did not complete and has no result artifact. No game scores, plays, spreads, wins, or partial outcomes were inspected; no strength or time inference is permitted.

The final trace record was call sequence **1719**, helper return code **2**, no timeout or CPU-limit flag, `bestplay_entered=false`, and no response/elapsed telemetry. Pinned Macondo v0.13.9 stderr reports `context deadline exceeded`, followed by a Go panic `index out of range [0] with length 0` in `ai/bot.endGameBest` at `elite.go:166`, at `return seq[0], nil` after the endgame solver returned an empty sequence. This is an opponent-side failure in the pinned Macondo code path, not evidence against the Mitsake candidate. The helper process terminated; the panel stopped and did not produce a result JSON.

## Seed disposition and evidence

Both M-985 blocks remain permanently retired. `20300575–20300674` was marked `INVOKED_RETIRED` before the launcher rejected the initial freeze hash, before any panel child/helper/game started. Replacement `20300675–20300774` was marked `INVOKED_RETIRED` before the single official attempt. Neither may be reused.

Artifacts in this directory include the smoke and official launch/status records, helper traces, logs, freeze, and outcome-blind audits. The passing smoke audit establishes only that the instrumentation completed one legal smoke game under the frozen configuration. The official integrity report is `M-985_official_integrity.json`; it records the missing results and failed process gate. No retry, seed substitution, outcome inspection, default change, or commit followed.

The M-985 strength hypothesis remains **untested**. Future Macondo comparisons must either use an independently validated rung without this SIMMING endgame panic or define a new, prospective opponent/runtime route; they cannot continue this closed block or change its criteria.
