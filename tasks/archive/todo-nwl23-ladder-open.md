# Todo: NWL23 ladder strength court (archived — HALTED)

**Parent:** `NWL23-MACONDO-ELITE`  
**Disposition:** **D-NWL23-LADDER-HALT** (2026-10-18 session 65)  
**Constraints:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)

```text
LOOP|initiative=NWL23-LADDER|status=HALTED|blocked_at=macondo-hasty-cgp|open_tasks=0|ex=104
```

## Phase N-4 — Benchmarks & guardrail

- [x] **N-12:** Register NWL23 seed block `20262231+`  
- [x] **N-13:** **EX-090** P0 remeasure (40 games) — mean −8.5  

## Phase N-5 — Depth

- [x] **N-14:** **EX-091** paired d1/d2 — gate **ambiguous** → depth-1  

## Phase N-6 — Fast ladder re-climb

- [x] **N-15:** EX-092 `macondo-hasty` — ambiguous; formal **blocked**  
- [x] **N-16:** EX-093 `macondo-no-leave` — significant_win probe  
- [x] **N-17:** EX-094 level1–4 common — probe wins  
- [x] **N-18:** EX-095 level1–4 prob — probe wins  
- [x] **N-19:** EX-096 `macondo-level5-prob` — ambiguous  

## Phase N-7 — Timing / simming

- [x] **N-20:** EX-106 SC-RUN — **cancelled** (rung 1 not cleared; D-NWL23-LADDER-HALT)  
- [x] **N-21:** EX-107 1-game simming — **cancelled** (same)  
- [x] **N-22:** EX-108/109 fast-ml/elite reorder — **cancelled** (same)  

## Phase N-8 — Exit

- [x] **N-23:** EX-110–114 simming family — **cancelled** (same)  
- [x] **N-24:** EXIT vs `macondo-elite` — **cancelled** (same)  
- [x] **N-25:** Optional heuristic sanity — **cancelled** (same)  

## Follow-up experiments (documented)

- [x] **EX-097–100:** HASTY oracle / trials=8 — formal rung 1 still blocked  
- [x] **EX-101:** `equity_minus_reply_score` — ambiguous −24.6  
- [x] **EX-102–103:** `max_equity` prefixes — ambiguous +28.8 / +18.5  
- [x] **EX-104:** `max_equity` 20-game main — ambiguous −7.0 (no confirm)  

**Resume:** new preregistered `EX-###` on rung 1 only; harness supports `--search-reply-eval` / `--search-rollout-utility` (session 65).
