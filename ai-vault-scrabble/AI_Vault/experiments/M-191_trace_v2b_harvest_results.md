# M-191 — Trace harvest v2b results

**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2b --max-loss-games 1 --max-positions-per-game 3 --harvest-id M-191-v2b-smoke --overwrite
```

**Output:** `traces/M-191-v2b-smoke.jsonl` — **3** rows, each with non-null `macondo_reply` (`notation`, `score`).

**Panel:** default EX-196 SC-RUN JSON (`20263572` loss path).

**Schema:** `traces/M-149_trace_jsonl_schema_v2.md` § v2b.
