# Session 108 — M-208 offline reply fit exit

**Date:** 2026-10-25  
**Phase:** `S-SEARCH-CORE-REPLY-CAL`  
**Rev:** `17f058f` (dirty)

## Done

- **M-208:** `scrabble_engine/calibration_reply.py` — reply-ply metric (timeline public-view match + per-seed Macondo replay cache); `m140_offline_reply_fit.py --v3-reply`.
- Vault: `M-208_offline_reply_fit_v3_memo.md`, `M-208_fit_summary.json`.
- Train: **22/44** replayable rows; `rollout_max_score_reply_match_rate=0.0`, `max_equity=0.0455`; proposed `search_depth2_macondo_reply_weight=**1.0**` (proxy grid argmax; still &lt;15% GO bar).
- Held-out `20263575`: 4 rows, **0%** max_score / max_equity match.
- Tests: `tests/test_calibration_reply.py` **2 passed**.

## Next

- **M-209:** GO/NO-GO memo — expect **HALT** Track C on train match unless M-211 fixture parity early.

## Loop

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-SEARCH-CORE-REPLY-CAL|status=ACTIVE|open_tasks=7|blocked=rung13|next=M-209|last_slice=M-208|last_gate=PASS
```
