# M710 disposition: exact native max-reply batching

**Date:** 2026-11-17. **Status:** parity and runtime gates passed. **Primary family:** Runtime, correctness, and measurement infrastructure (no substantive streak change). **No strength inference.**

## Result

The two focused Tier1 tests passed, covering duplicate/blank racks, an empty board, a placed-tile board, no-legal-reply behavior, batch order, exact max-score parity, and legal-move-count parity against exhaustive `native_list_plays` results. Source/runtime freeze SHA-256: `02164eb115c9a98edb5071db5aed82066aea1398ec5c0d8daa0c1785db6b4cc7`.

On 20 fresh local boards at ply 12 with 16 physically supported rack proposals per board, all 320 max-score/count pairs matched exactly. Each arm had one warm-up and five randomized paired timing repetitions. The batched exact max-only API passed all preregistered gates:

- Median paired batch/reference latency ratio: **0.1753** (about 5.7x faster).
- Batch faster on **20/20** state medians.
- 90th-percentile state ratio: **0.2310**.
- Exact score/count parity: **320/320**.

Full per-seed timings and hashes are in `M-710_runtime_results.json`. The gain is partly attributable to avoiding full reply-list materialization and repeated Python bridge calls; it is measured on the registered 16-rack workload. It does not establish a 5.7x end-to-end search speedup or stronger play.

## Disposition

Retire local seeds 7100201-7100220. No M709 states/outcomes were used. No Macondo seeds or competitive games were used; next fresh Macondo seed remains 20296618. No production/default/champion/EX-182 change. The tested batch primitive is suitable for a fresh M711 one-reply root-ranking feasibility/decision diagnostic, subject to new preregistration, new states, and the same exact oracles.

## Reproduction

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m710_max_reply_batch.py -q
.\.venv\Scripts\python.exe scripts/m710_freeze.py verify
.\.venv\Scripts\python.exe scripts/m710_runtime_batch.py
```

The final command uses retired one-shot seeds and must not be rerun for new evidence.
