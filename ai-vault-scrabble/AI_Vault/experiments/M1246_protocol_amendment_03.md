# M1246 protocol amendment 03: retry02 infrastructure failure

Recorded after retry02 terminated and after the stdout-tail exposure described below, before comparative analysis. This amendment records disposition only; it does not change the hypothesis, gates, or inferential status.

Retry02 control completed 200/200 games and its independent audit exited 0. Retry02 candidate completed 142 games, then returned `TimeoutError: timed out waiting for SIU engine` at `game_index=142`, seed `20302582`; the panel and durable runner exited nonzero. The candidate audit and paired summary were not produced. The run status is `integrity_failed_no_inference`.

The failure establishes an SIU response timeout. Its underlying cause is not established. The source freeze (13 source/asset entries) and dependency supplement (179 entries) were rechecked after termination: all 192 hashes matched. No source change occurred during the run.

During failure diagnosis, the candidate stdout tail printed per-game spread lines from completed candidate games. This was an outcome exposure before both audits. No arm comparison, summary, or inference was computed; all M1246 retry02 outcomes are excluded. Future status checks must read only progress record types/counts and runner state until every required audit succeeds.

The shared block `20302511–20302610` remains `INVOKED_RETIRED` and must never be resumed or reused. The incomplete candidate arm does not satisfy the preregistered integrity gate. M1246 retry02 is closed with no strength inference and no champion change. Any future clocked comparison requires a new prospective protocol, a fresh seed block, and an independently validated failure policy before invocation.
