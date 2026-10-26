# Session 105 — S-RUNG13-SIMMING-CLOSE (mid-phase)

**Date:** 2026-10-25  
**LOOP:** `S-RUNG13-SIMMING-CLOSE` — M-189–M-202 **DONE**; M-196/M-203/M-204 **open**

## Shipped

- M-189 charter + EX-203/EX-204 seed rows
- M-190 determinism harness v2 (**FAIL** on `20263571`, artifact + pin list)
- M-191 v2b `macondo_reply` harvest (`M-191-v2b-smoke.jsonl`)
- M-192 charter; M-193 reply **HALT**; M-194 N/A
- M-195 EX-200 confirm prereg
- M-197 endgame call-path test + memo
- M-198 late batch JSONL (12 rows)
- M-199/M-200 inflection **HALT**
- M-201 fit → EX-203 knob `search_leave_weighted_rack_sample=0.35`
- M-202 EX-203 prereg (no EX-204)

## In flight

- **EX-200 confirm 10g** — `ex043_macondo_panel.py` → `bench-external/EX-200_confirm10_20263621_10games.json`

## Tests

`python -m pytest --tb=line --override-ini addopts= -q` — **389 passed**, 1 skipped (after `test_ops_dashboard_state` phase fix)

## Next

1. Vault `EX-200_confirm10_results.md` + `classify_prefix_panel` when JSON lands  
2. EX-203 SC-RUN 5g (serial after M-196)  
3. M-204 synthesis + rung 13 disposition
