# M-145 — game timeline JSONL schema (v1)

**Producer:** `scripts/game_timeline_replay.py`  
**Storage:** `AI_Vault/experiments/traces/*.jsonl` (append-only batches)

One JSON object per line = **one completed turn** after replay vs a Macondo opponent on the panel seed, with frozen **EX-182** search court on the search seat.

Distinct from **M-138** trace v1 (sparse search-decision rows on loss games only).

## Fields

See script module docstring for the canonical list. Highlights:

| Field | Role |
| --- | --- |
| `spread_search` | Search seat score minus opponent after the move |
| `bag_count` | Tiles in bag after the move |
| `player` | Seat that just played |
| `search_diagnostics` | Depth-2 stats on search moves; `null` on opponent moves |
| `phase` | Heuristic `opening` / `midgame` / `late` for M-146 inflection work |

## Smoke (M-145)

From `ai-vault-scrabble/`:

```text
python scripts/game_timeline_replay.py --seed 20263571 --overwrite --timeline-id M-145-smoke
```

Expect **≥10** lines in `AI_Vault/experiments/traces/M-145-smoke.jsonl` (full game vs `macondo-simming` on EX-196 confirm seed).
