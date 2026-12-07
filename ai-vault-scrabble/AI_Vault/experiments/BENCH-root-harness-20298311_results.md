# BENCH root harness 20298311 — baseline only

Opponent: **frozen heuristic** (search vs heuristic, champion 6×4). **Not Macondo.**

| Item | Value |
| --- | --- |
| Seeds | `20298311`–`20298314` (registered before match) |
| Lexicon | local NWL23 `mitsake/lexicons/nwl23.txt` |
| Moves/Sec | 243327.23 legal plays/s on frozen after-one-greedy opening |
| score_rate | 0.5 (50.0%); SE 0.289; 95% CI −0.066 to 1.066 |
| mean spread | **+62.0** (95% CI **−74.6** to **+198.6**) |
| W/D/L | 2–0–2 |
| JSON | `BENCH-root-harness-20298311.json`, `BENCH-champion_vs_heuristic_20298311_4games.json` |
| Engine snapshot | `BENCH-root-harness-20298311-engine-snapshot.zip` + `.manifest.json` |

Engine snapshot identity: **current tested correctness-gate snapshot; baseline match identity unproven**. Not the proven exact four-game arm. See `BENCH-root-harness-20298311-engine-snapshot.md`.

No promotion. No default change. Missing-metric substitution is forbidden; overwrite is refused.
