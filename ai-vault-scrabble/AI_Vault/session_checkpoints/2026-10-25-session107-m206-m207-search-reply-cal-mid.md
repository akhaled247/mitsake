# Session 107 — M-206 / M-207 search-reply cal mid

**Date:** 2026-10-25  
**Phase:** `S-SEARCH-CORE-REPLY-CAL`  
**Rev:** `17f058f` (dirty)

## Done

- **M-206:** `--search-isolated` harness v3 + `M-210` contract + `M-206_search_isolated_harness_results.md` (smoke **FAIL** `search_moves_stable`; documented pins).
- **M-207:** Train v2b harvest `M-207-train.jsonl` — **44** labeled rows (46 total) on seeds `20263571`–`20263574`; `--seeds` flag on `m99_trace_harvest.py`.
- Tests: `test_determinism_search_isolated.py` **2 passed**.

## Next

- **M-208:** `calibration_reply.py` + `m140 --v3-reply` on `M-207-train.jsonl`; held-out `20263575` harvest row for metric only.
- **M-209:** GO/NO-GO vs 15% reply match bar.

## Loop

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-SEARCH-CORE-REPLY-CAL|status=ACTIVE|open_tasks=8|blocked=rung13|next=M-208|last_slice=M-207|last_gate=PASS
```
