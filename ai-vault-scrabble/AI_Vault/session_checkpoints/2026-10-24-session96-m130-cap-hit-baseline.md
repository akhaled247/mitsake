# Session 96 — M-130 cap-hit baseline

**Date:** 2026-10-24  
**Phase:** S-RUNG13-SERIAL-B  
**Git:** `4818b79` dirty  
**Slice:** M-130 (measure-only)

## Done

- Re-profiled EX-182 court: union self-play + 3 fixtures + M-118 trace/midgame script.
- Artifacts: `M-130_profile_union_cap_hits_ex182.json`, `M-130_profile_midgame_cap_hit.json`.
- Memo: `experiments/M-130_cap_hit_baseline_pre_slice_c.md`.
- Regenerated `experiments/diagnostics/cap_hit_runs_catalog.html` (44 bars).

## Key numbers (baseline for M-133)

- Trace @ 1200 ms: **100%** cap-hit (24/24); self-play live **95.65%** (22/23).
- Fixtures aggregate **66.67%** (2/3); midgame 12-plies one-shot cap-hit.

## Next

- **M-131:** go/no-go for one throughput slice C lever (`search.rs` / `native_bridge.py`).
