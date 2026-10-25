# M-150 — M-99 trace v2 harvest smoke

**Panel:** `bench-external/EX-196_confirm_20263571_10games.json` (loss seeds from panel)  
**Output:** `traces/M-150-v2-batch.jsonl` — **8** rows (**2** loss games × **4** positions)  
**Schema:** v2 (`top_candidates` + `macondo_reply: null`)

## Command

From `ai-vault-scrabble/`:

```text
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2 --max-loss-games 2 --max-positions-per-game 4 --harvest-id M-150-v2-batch --overwrite --panel-json AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json
```

**git:** dirty tree on `4818b79` base; use project `.venv` + `maturin develop` for rust court replay.

## Validation

All rows have `schema_version: 2`, non-empty `top_candidates` (8 entries default), `macondo_reply: null` per M-149 v2a.
