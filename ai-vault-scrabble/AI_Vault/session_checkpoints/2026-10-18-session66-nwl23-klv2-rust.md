# Session 66 — NWL23 klv2 rollout fix + Rust loader (EX-105–113)

**Date:** 2026-10-18  
**git:** `ed5470f` (dirty)

## Code

- Route NWL23 search off Rust rollout when klv2 missing; re-enable when `init_nwl23_klv2` loaded (`agents.py`, `klv2_reader.py`, `native_bridge.py`)
- **Rust:** `scrabble_native/src/klv2.rs`, `evaluate.rs`, PyO3 `init_nwl23_klv2` / `clear_nwl23_klv2`
- Tests: `tests/test_nwl23_rust_rollout.py` (+3 cases)

## Experiments (formal rung 1 `macondo-hasty-cgp`)

| EX | Knob | Mean spread | Gate |
| --- | --- | --- | --- |
| EX-105 | Python klv2 rollout | −18.1 | ambiguous |
| EX-106 | depth-2 @ 1200 ms | −27.7 | ambiguous |
| EX-107 | max_equity (10g) | −12.4 | ambiguous |
| EX-109 | candidates=1 (10g) | +8.3 | ambiguous |
| EX-110 | candidates=1 (40g) | −32.2 | significant_loss band |
| EX-112 | Rust klv2 + champion | −26.1 | ambiguous |
| EX-113 | max_equity + Rust klv2 | −18.5 | ambiguous |

**Ladder:** formal rung 1 **still not cleared** (`significant_win` not met). **D-NWL23-LADDER-HALT** stands.

## Tests

`pytest` **333 passed**, 1 skipped (~306 s) with `.venv` + `maturin develop --release`.

```text
LOOP|initiative=NWL23-LADDER|status=ACTIVE_SLICE|gate=PASS|tests=333|rung1=BLOCKED|last_ex=113
DONE|session66|fix=rust_klv2_rollout;ex=105-113;ladder=not_cleared;pytest=333
```
