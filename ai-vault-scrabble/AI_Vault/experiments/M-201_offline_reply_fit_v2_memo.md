# M-201 — Offline reply fit v2

**Inputs:** `traces/M-191-v2b-smoke.jsonl` (3 rows; no peek at `20263661+` games)

**Command:**

```text
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py --jsonl AI_Vault/experiments/traces/M-191-v2b-smoke.jsonl
```

## Fit summary

| Metric | Value |
| --- | --- |
| `macondo_reply_rows` | 3 |
| `macondo_reply_notation_match_rate` | **0.0** (chosen ≠ Macondo CGP reply — expected for depth-2 vs simming) |
| `cap_hit_fraction` | 1.0 |

## Proposed **one** online knob for **EX-203**

| Knob | Value | Rationale |
| --- | --- | --- |
| `search_leave_weighted_rack_sample` | **0.35** | Increase trial rack realism vs v2b reply mismatch; serial step from EX-200 **0.25** on held-out `20263661+` only |

**Not proposed:** `depth2_equity_gap_max` (EX-197 lesson); rust reply (M-193 HALT).
