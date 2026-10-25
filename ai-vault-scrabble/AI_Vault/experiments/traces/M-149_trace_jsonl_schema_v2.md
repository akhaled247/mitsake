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

## Smoke

```text
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2 --max-loss-games 1 --max-positions-per-game 1 --harvest-id M-149-smoke --overwrite
```
