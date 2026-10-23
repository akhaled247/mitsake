# M-95 — selective depth-2 via equity gap (measure-only)

**Preregistered:** 2026-10-22 (session F)

## Hypothesis

EX-185 showed **100%** depth-2 cap hits under Python `level5_mix`. Skip depth-2 when equity rank-1 clearly leads rank-2 (`equity_gap > threshold`) to save wall time without changing obvious plays.

## Knob (code)

`SearchAgent.depth2_equity_gap_max` — when set, use depth-**1** rollouts if `equity(#1) - equity(#2) > max` (disables rust path while set).

## Micro-bench (no strength panel)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest tests/test_depth2_equity_gate.py -q
.\.venv\Scripts\python.exe scripts/profile_depth2_equity_gate.py
```

## Future strength

Any confirm panel needs a new `EX-###` + seeds in `benchmark-seeds.md` (not part of M-95).
