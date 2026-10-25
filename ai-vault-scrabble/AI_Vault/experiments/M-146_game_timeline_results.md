# M-146 — EX-196 confirm timeline batch + inflection

**Panel:** `bench-external/EX-196_confirm_20263571_10games.json`  
**JSONL:** `traces/M-146-ex196-batch.jsonl` (**189** turns, **8** seeds `20263571`–`20263578`)  
**Command:**

```text
.\.venv\Scripts\python.exe scripts/game_timeline_replay.py --max-games 8 --overwrite --timeline-id M-146-ex196-batch
.\.venv\Scripts\python.exe scripts/analyze_game_timeline_inflection.py AI_Vault/experiments/traces/M-146-ex196-batch.jsonl
```

**Machine summary:** `M-146_inflection_summary.json`

## Per-seed inflection (spread_search swing)

| Seed | Final spread | Swing (max−min) | Largest single-turn drop | Drop turn | Opening (ply≤7) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20263571 | +19 | 117 | 84 | 1 | −43 |
| 20263572 | −28 | 151 | 92 | 12 | −43 |
| 20263573 | +310 | 323 | 65 | 11 | +155 |
| 20263574 | +116 | 179 | 115 | 14 | +70 |
| 20263575 | +171 | 267 | 86 | 19 | +96 |
| 20263576 | +91 | 132 | 77 | 18 | +24 |
| 20263577 | −118 | 172 | 90 | 5 | −117 |
| 20263578 | −37 | 156 | 78 | 2 | +61 |

**Losses (final spread < 0):** `20263572`, `20263577`, `20263578`.

## Phase read (heuristic)

- **Opening shocks:** several seeds show large `max_single_turn_drop` at low `turn_index` (e.g. `20263571` drop 84 at ply 1; `20263578` at ply 2).
- **Midgame:** `20263572` max drop at ply **12** (`midgame` phase tag on most plies 8–27).
- **Late:** largest drops also appear at ply **18–19** (`late` bag ≤10) on wins — endgame rack pressure, not only opening.

**Caveat (M-147):** dual replay on `20263571` **fails** move parity; treat cross-rerun spread as non-binding. Inflection within **one** JSONL replay is still diagnostic.
