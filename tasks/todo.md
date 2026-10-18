# Todo: NWL23 migration + Macondo ladder (infra slice)

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Ladder court (open):** [`tasks/archive/todo-nwl23-ladder-open.md`](archive/todo-nwl23-ladder-open.md)

```text
LOOP|initiative=NWL23-MACONDO-ELITE|open_tasks=0|phase=infra_COMPLETE|gate=PASS|tests=326|ladder=deferred
```

## Phase N-0 — Bootstrap

- [x] **N-0:** **D-NWL23-SUPERSEDE** in `DECISION_LOG.md`  
- [x] Checkpoint: `tasks/plan.md` + `tasks/todo.md` only active task files  

## Phase N-1 — Macondo stack

- [x] **N-1:** Macondo **v0.13.8** pinned (`docs/plan/benchmark-opponents.md`); `NWL23.kwg` on disk  
- [x] **N-2:** `scripts/vendor_macondo_nwl23_data.py` + `tests/test_vendor_macondo_nwl23_data.py`  
- [x] **N-3:** Full CGP smoke NWL23 — `AI_Vault/experiments/NWL23_macondo_full_smoke_results.md`  
- [x] **N-4:** **HASTY_PLUS_ENDGAME** remains **SKIP** (**D-S4-HPEG**)  

## Phase N-2 — Product lexicon

- [x] **N-5:** `lexicons/nwl23.txt` (212868 words) via `export_nwl23_wordlist_from_kwg.py`; `NWL23_ATTRIBUTION.txt`  
- [x] **N-6:** `default_lexicon_path()` → `nwl23.txt`; CGP default `NWL23`; match uses game lexicon token  
- [x] **N-7:** Attribution + vault export note (README sweep optional)  
- [x] **N-8:** `pytest` **326 passed**, 1 skipped (2026-10-18)  

## Phase N-3 — Bot alignment

- [x] **N-9:** `AI_Vault/NWL23_BOT_POLICY_ALIGNMENT.md`  
- [x] **N-10:** NWL23 `klv2` → `leave_value(..., lexicon_name=nwl23)`  
- [x] **N-11:** `effective_cgp_bot_code` NO_EG fallback **lexicon-gated** (ENABLE1 only)  

## Deferred (strength court)

Macondo ladder re-climb + elite exit → [`archive/todo-nwl23-ladder-open.md`](archive/todo-nwl23-ladder-open.md) (N-12…N-25).
