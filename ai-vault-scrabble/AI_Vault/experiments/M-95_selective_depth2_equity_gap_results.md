# M-95 — selective depth-2 equity-gap gate (micro-bench)

**Prereg:** `M-95_selective_depth2_equity_gap_preregistration.md`  
**pytest:** `tests/test_depth2_equity_gate.py` (2 passed)

## Opening fixture (`sample_opening.json`)

| Metric | Full depth-2 | Gated (`gap_max = gap - 1`) |
| --- | --- | --- |
| `rollout_elapsed_ms` | ~2574 | ~2513 |
| `depth2_equity_gated` | false | **true** |
| `depth2_cap_hit` | false | n/a (depth-1) |

Gap top-2 equity on fixture: **~7.8**. Gate is conservative on obvious leaders; strength impact unmeasured until a preregistered `EX-###`.
