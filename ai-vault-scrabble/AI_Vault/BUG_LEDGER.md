# Bug ledger

No open defect with a failing test.

| ID | Status | Note |
| --- | --- | --- |
| B-001 | fixed before the match runs | `summarize` emitted `NaN` for a one-game series, which is not strict JSON. Intervals are now null when `n < 2`. The HY-001 and HY-002 files were already valid and were not rewritten. |

If a later test fails, add a row here and a regression test. Do not delete the row when it is fixed.
