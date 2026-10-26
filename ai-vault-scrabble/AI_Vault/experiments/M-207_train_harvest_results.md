# M-207 — Train v2b harvest results

**Command:**

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2b ^
  --harvest-id M-207-train ^
  --panel-json AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json ^
  --seeds 20263571,20263572,20263573,20263574 ^
  --max-positions-per-game 12 --overwrite
```

**Output:** `traces/M-207-train.jsonl`  
**`harvest_id`:** `M-207-train`  
**`git_revision`:** dirty tree @ `17f058f` + local edits

| Metric | Value |
| --- | ---: |
| Total rows | **46** |
| Rows with non-null `macondo_reply` | **44** (≥40 **PASS**) |
| Seeds | `20263571`×11, `20263572`×12, `20263573`×12, `20263574`×11 |

**Note:** Two terminal harvested moves had no opponent reply ply (game ended before Macondo seat moved); excluded from reply-fit denominators.

**Harness context:** M-206 dual-run `search_moves_stable` **false**; harvest is single-run per [`M-206_search_isolated_harness_results.md`](M-206_search_isolated_harness_results.md).

**Next:** M-208 reply-ply metric + `m140` v3 fit on this JSONL (held-out `20263575` not in file).
