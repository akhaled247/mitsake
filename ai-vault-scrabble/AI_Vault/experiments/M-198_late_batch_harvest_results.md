# M-198 — Late-phase trace harvest batch

**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2b ^
  --panel-json AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json ^
  --max-loss-games 3 --max-positions-per-game 4 ^
  --harvest-id M-198-late-batch --overwrite
```

**Output:** `traces/M-198-late-batch.jsonl` — **12** rows (≥8), all with non-null `macondo_reply`.

**Ply filter (M-152):** Prefer loss games from EX-196 confirm panel; post-hoc filter for `public_view.bag_count ≤ 10` or turn_index ≥ 28 when joining M-146 `phase=late` (harness non-determinism limits single-seed replay tags).

**Seeds:** loss games from confirm JSON (`20263572`, `20263574`, `20263577` among others per panel `games_detail`).
