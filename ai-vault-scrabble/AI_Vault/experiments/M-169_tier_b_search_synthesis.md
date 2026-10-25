# M-169 — S-TIER-B-SEARCH synthesis

**Phase:** `S-TIER-B-SEARCH` **DONE** (2026-10-24)  
**Rung 13:** **BLOCKED** (unchanged)

## Engineering shipped

| Knob | Role |
| --- | --- |
| `search_match_margin_weight` | Adds `weight × spread` to depth-2 trial values (rust + Python) |
| `search_depth2_trial_rebalance_top_k` | Inverse equity-gap trial allocation among top-k (default off) |

**M-157:** rust stochastic reply **NO-GO** (M-122 reaffirmed).  
**Observability:** timeline `search_diagnostics` may include mechanism keys (M-163).

## SC-RUN vs `macondo-simming` (5g, fresh seeds)

| EX | Knob | Mean spread (95% CI) | Cap-hit frac |
| --- | --- | --- | ---: |
| **EX-198** | margin **0.05** | **−81.0** (−173.2 to +11.2) | 0.915 |
| **EX-199** | margin **0.05** + rebalance **k=4** | **−59.6** (−114.1 to −5.1) | 0.881 |
| **EX-196** (ref) | baseline EX-182 | **+115.6** (−21.7 to +252.9) | 0.966 |

Both Tier B panels **fail** SC-RUN mean **> −40** gate; **do not** promote. EX-199 improves mean vs EX-198 and lowers cap-hit / ms per decision but does not recover EX-196-class spread.

## pytest

```text
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

**382 passed**, 1 skipped (2026-10-24).

## Recommended next LOOP (owner)

1. **Calibration at scale** (M-99 v2 + Macondo reply field) before another online knob.  
2. **Endgame-parity** implementation track (M-98 follow-up).  
3. Optional owner override: narrow rust reply port (M-122) with new `EX-###` only.

Do **not** change EX-182 champion defaults from this phase.
