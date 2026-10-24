# Session 94 — M-117 S-ENGINE-CORE-V2 phase exit

**Date:** 2026-10-23  
**Slice:** M-117 (session 8)  
**Git:** `4a22c28` (dirty)

## Phase summary

**S-ENGINE-CORE-V2** complete (M-110–M-117). Rung 13 remains **BLOCKED** on simming lead court (EX-182 **+15.3** ambiguous); this phase targeted throughput + one general knob on **promotion** opponent.

| Track | Outcome |
| --- | --- |
| Measure | Bottleneck = depth-2 cap / rollout; GADDAG **deferred** (M-111) |
| Throughput | Rust depth-2 bag scratch + cap-hit fast path (M-112); ~7–27% fixture wall vs M-110 (M-113) |
| Search | EX-190 **`trials=10`** vs EX-182 court |
| Panels | Hasty-cgp SC-RUN **−18.0** (CI crosses 0); 10g **−24.6** ambiguous; simming diagnostic **crushed** |

## CONSTRAINTS.md gate

```text
cd ai-vault-scrabble
python -m pytest --tb=line --override-ini addopts= -q
```

**Result:** **363 passed**, 1 skipped (2026-10-23). Unit suite **PASS**.

(SC-1 P0 panels not re-run this phase — not required for M-117 exit per phase spec.)

## Archive

- `tasks/archive/todo-engine-core-v2-completed.md`
- `tasks/todo.md` — no active phase table; initiative idle pending owner

## Packets

```text
STAT|id=M-117|status=PASS|pytest=363|phase=S-ENGINE-CORE-V2|disposition=DONE|rev=4a22c28|dirty=1
DONE|id=M-117|status=PASS|phase_exit=engine-core-v2|next=owner|rung13=BLOCKED
```
