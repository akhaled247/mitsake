# M-138 — M-99 trace JSONL schema (v1)

**Producer:** `scripts/m99_trace_harvest.py`  
**Storage:** `AI_Vault/experiments/traces/*.jsonl` (append-only batches)

See script module docstring for field list. Each line is one search decision on a **loss** game replayed vs `macondo-simming` with frozen **EX-182** court.

**Smoke:** `--dry-run` lists loss seeds; `--max-loss-games 1 --max-positions-per-game 1` for minimal Macondo replay.
