# Session 90 — M-113 throughput slice B

**Date:** 2026-10-23  
**Slice:** M-113 (S-ENGINE-CORE-V2 session 4)  
**Git:** `4a22c28` (dirty)

## Done

- Confirmed M-112 gains vs M-110 baseline on EX-182 fixtures (−17% to −27% wall on three positions).
- Self-play cap-hit **0.71 → 0.50**; wall **31.8 s** / 24 decisions (new profile fields).
- `M-113_throughput_slice_b.md` + JSON artifacts; no second rust slice.
- Extended `profile_union_court_cap_hits.py` with fixture/self-play wall metrics.

## Next

- **M-114:** EX-190 prereg + seed registration.

## Packets

```text
STAT|id=M-113|status=PASS|fixture_wall_delta=-16.5pct_opening|cap_hit_frac=0.50|scrun=deferred_m115|rev=4a22c28|dirty=1
DONE|id=M-113|status=PASS|artifacts=M-113_throughput_slice_b.md|next=M-114|code=profile_hook_only
```
