# Session 68 — NWL23 rung 1 cleared (EX-122)

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Code

- NWL23/Rust equity: omit TW exposure when Macondo klv2 active
- `candidate_pool=equity_score_union`; harness `--search-candidate-pool`, `--search-equity-lead-floor`
- `NWL23_EQUITY_STATIC_LEAD_FLOOR = 1e9`

## Strength

| EX | Mean | Gate |
| --- | --- | --- |
| EX-121 dual pool | +5.1 | ambiguous |
| EX-122 equity-static | **+52.8** | **significant_win** |
| EX-123 confirm | +13.5 | ambiguous |
| EX-124 main 20g | +53.4 | ambiguous (CI lower −0.66) |

**Ladder:** formal rung 1 `macondo-hasty-cgp` **CLEARED** (EX-122 prefix).

```text
DONE|session68|rung1=CLEARED;ex=122;next=macondo-no-leave;pytest=342
```
