# M1079: SIMMING vs current Mitsake champion feasibility pair

**Purpose:** one fresh local two-game seat-swap feasibility pair after seedless SIMMING API preflight. This is not a strength estimate, adoption comparison, or promotion route.

## Frozen route

- Opponent: installed Macondo v0.13.9 `SIMMING_BOT` (`macondo-elite`), commit `8a2a24b`, using the pinned M964 context-bound helper, NWL23 KWG/KLV2, English tile distribution, one helper worker, and `GOMAXPROCS=1`.
- Mitsake: current native champion; current engine build and settings are frozen in the source manifest. Search parallel workers remain one for the pinned panel configuration.
- Two games share fresh seed `20301637`; champion takes seat 0 in game 0 and seat 1 in game 1. Both games use the same 60,000 ms cumulative charged choose-wall clock per actor. Charge helper startup, IPC, and parsing to Macondo; helper BestPlay duration remains diagnostic.
- Each ordinary SIMMING context-cap result is usable only when exactly one metric exists, completed iteration count is positive, emitted action semantically matches the ranked first move, and the move is legal. Exact/pre-endgame results require a completed uncancelled metric and legal action; capped exact work remains a distinct no-proof clock adjudication, never a pass or fallback. Pass/exchange/play semantics use the existing frozen parser and legal checker.

## Preflight and integrity

Before reserving the seed, require M1077 seedless evidence to show a cold ordinary legal rank-1 result with positive completed work, a legal completed exact bag-empty result, and a legal completed pass result; verify pinned assets, current native champion legality, and the existing clock harness. Freeze this preregistration, runner, seedless evidence, source/runtime assets, and native build before games.

Persist each turn and game durably. Require exactly two terminal/adjudicated seat-swapped games, legal applied actions, no unclassified decision errors, one metric for every Macondo call, replayable Mitsake public views with no hidden rack/bag data, valid event digests, and bilateral clock reconciliation. Any integrity failure stops the run, leaves the one-seed block `INVOKED_RETIRED`, and permits no outcome analysis or retry. A provenance-verified exact/pre-endgame no-proof adjudication is expected operational behavior: accept it only with one emitted metric, context-deadline provenance, no fallback, and no applied action, then continue the seat swap. Missing or inconsistent provenance is an integrity stop. Any such forfeit makes feasibility fail, with no strength inference. If both games and integrity summary complete, mark the block `CONSUMED` even if a recorded operational forfeit makes feasibility fail.

M1078 seed 20301636 remains INVOKED_RETIRED and is excluded; its frozen runner stopped after a valid exact no-proof adjudication because it classified every decision_error as an integrity failure. This new runner admits only the narrowly specified provenance above.

The pair is descriptive only. It can establish route execution and trace/clock feasibility, not competitive superiority. M1038 remains `RESERVED_NOT_INVOKED` and untouched. No seed reuse, NWL23 upload, or external Macondo contact.
