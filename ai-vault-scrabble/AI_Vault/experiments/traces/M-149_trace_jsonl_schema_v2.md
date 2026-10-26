# M-149 — M-99 trace JSONL schema v2

**Producer:** `scripts/m99_trace_harvest.py --schema-v2`  
**v1 reference:** `M-138_trace_jsonl_schema.md`

## Additions (schema_version **2**)

| Field | Type | Notes |
| --- | --- | --- |
| `top_candidates` | list | Up to `--top-k` (default 8) root plays from union pool at decision time |
| `top_candidates[].notation` | str | CGP-style |
| `top_candidates[].score` | int | Move score |
| `top_candidates[].equity` | float | Static equity before rollout |
| `macondo_reply` | null | **v2a:** reserved; per-turn CGP reply deferred to v2b |

## v2b (`--schema-v2b`)

Same as v2; `macondo_reply` is populated on harvested rows:

| Field | Type | Notes |
| --- | --- | --- |
| `macondo_reply` | object | Opponent CGP move **after** our harvested `chosen` move |
| `macondo_reply.notation` | str | CGP-style |
| `macondo_reply.score` | int | Move score |

Producer flag: `scripts/m99_trace_harvest.py --schema-v2b`.

## Smoke

```text
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2 --max-loss-games 1 --max-positions-per-game 1 --harvest-id M-149-smoke --overwrite
```
