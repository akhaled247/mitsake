# Session 67 — NWL23 equity alignment (EX-114–120)

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Code

- NWL23 `equity()` omits TW exposure (Macondo HASTY parity); Rust skips exposure when klv2 loaded
- `parse_macondo_play_line` uses `placement_score_total` (int score)
- Diagnostics: `scripts/nwl23_hasty_policy_audit.py`, `scripts/nwl23_heuristic_macondo_panel.py`
- Tests: `tests/test_nwl23_equity_exposure.py`

## Experiments (formal rung 1 `macondo-hasty-cgp`)

| EX | Knob | Mean spread | Gate |
| --- | --- | --- | --- |
| EX-114 | no-exposure equity (code) | −11.2 | ambiguous |
| EX-115 | `max_equity` post EX-114 | −9.9 | ambiguous |
| EX-116 | candidates=1 | −43.3 | crushed |
| EX-117 | depth-2 @ 1200 ms | −12.6 | ambiguous |
| EX-118 | candidates=12 prefix | −7.0 | ambiguous |
| EX-119 | candidates=12 main 40g | −12.7 | ambiguous |
| EX-120 | `equity_minus_reply_score` | −14.1 | ambiguous |

**Ladder:** formal rung 1 **not cleared** (`significant_win` not met). Best prefix EX-118 (−7.0).

## Tests

`pytest` **338 passed**, 1 skipped (~257 s + new tests).

```text
LOOP|initiative=NWL23-LADDER|status=ACTIVE_SLICE|gate=PASS|tests=338|rung1=BLOCKED|last_ex=120|code=exposure_align
DONE|session67|ex=114-120;ladder=not_cleared;fix=nwl23_equity+macondo_score;pytest=338
```
