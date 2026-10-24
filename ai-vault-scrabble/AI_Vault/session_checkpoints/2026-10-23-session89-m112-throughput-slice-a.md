# Session 89 — M-112 throughput slice A

**Date:** 2026-10-23  
**Slice:** M-112 (S-ENGINE-CORE-V2 session 3)  
**Git:** `4a22c28` (dirty)

## Done

- Rust `search_choose_depth2`: bag scratch reuse + cap-hit fast path (`search.rs`).
- `maturin develop --release`; `pytest` **363 passed**, 1 skipped.
- Profile vs M-110: opening fixture wall **−7.2%**; moves unchanged (`M-112_throughput_slice_a.md`, `M-112_profile_three_positions_ex182.json`).
- Self-play cap-hit fraction **0.71 → 0.57** (faster in-cap depth-2 mass).

## Next

- **M-113:** Micro-bench / wall vs pre-M-112 baseline on fixture or SC-RUN class.

## Packets

```text
STAT|id=M-112|status=PASS|change=rust_depth2_cap_path|opening_wall_delta=-7.2pct|pytest=363|rev=4a22c28|dirty=1
DONE|id=M-112|status=PASS|artifacts=M-112_throughput_slice_a.md|next=M-113|gate=pytest_pass
```
