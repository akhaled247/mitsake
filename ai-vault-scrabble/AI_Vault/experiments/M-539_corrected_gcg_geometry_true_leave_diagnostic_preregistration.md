# M539 preregistration: corrected GCG geometry and true-leave diagnostic

**Date:** 2026-11-13. **Class:** opened-trace replay parity and posterior mechanism diagnostic; no strength inference.

## Motivation

M538 had exact history parity on two of five states. Three failed GCG replay because the serializer assumed the move notation start and axis always described the full GCG main word. Trace deltas show omitted pre-existing prefix tiles and a one-tile placement whose valid main word runs through adjacent existing tiles.

## Frozen procedure

- Reuse the five already registered public state selections and exact true-leave/budget scoring protocol from M538, with no new seed or selection changes.
- Correct only GCG serialization: derive actual placed squares from before/after boards; infer axis from multi-square geometry, and for a one-tile placement choose an axis containing the longest contiguous existing/new word; extend both ends through contiguous board tiles; emit `.` for every pre-existing square. Require the count of non-dot GCG tiles to equal the public board-delta tile count.
- Rebuild each fixture, then run the same three budgets (1, 5, 10), one call each, using the frozen M538 history-aware helper and same fixed seed/thread/clock/timeouts. Exact parity must pass before each call. Any parity failure stops calls for that fixture; timeout is saved and not retried.
- Record posterior LiftBits against the true pre-draw leave, inference time/leaf count/posterior size, context status and move. Do not pool M538's incomplete cohort with M539.

## Gate

All five exact parity gates and inference attempts must pass to interpret the five-state mechanism statistic. The primary hypothesis gate remains positive LiftBits at budget 10 in at least 3/5 groups. This remains exploratory/opened-trace evidence, not strength or independent confirmation.
