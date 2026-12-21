# M-1042 — align cooperative movegen deadline with depth-2 cap origin

**Registered 2026-12-13 before implementation/profile.** Local-only; no games, Macondo, official seeds, default changes, or M-1038 invocation. M-1039 remains gate-failed; M-1040 interrupted; M-1041 complete but its proposed equal-deadline comparator is invalid because the cooperative deadline began at native call entry while the ordinary depth-2 cap began after root generation/ranking. M-1041 remains immutable and is not a pass for this protocol.

## Hypothesis and implementation boundary

When root generation is excluded from the depth-2 cap (the default), cooperative **inner** movegen workers should inherit an absolute deadline derived from the same `started` instant used by depth-2 `cap_reached`, with the already implemented 15 ms final-ranking reserve. Root generation behavior remains governed by its existing outer guard. If root generation is included, both origins are `call_started` and the deadlines coincide. Interrupted inner trials remain incomplete, never pass or fold.

## Frozen local comparison

Fresh fixtures: **10403007** early (4 greedy plies), **10403017** mid (10 plies), **10403027** late (bag 7–14, maximum 100 plies). No replacement if phase misses. Four paired replicates/position, arm order shuffled by `Random(10403039)`, paired RNG `fixture_seed ^ (0x10420000 + replicate_index)`. Warm each arm once before timed repeats; warmups excluded.

Same search configuration as M-1041, with 12×64, parallel inner movegen, one root worker.

- **C1200:** no cooperative cancellation, 1200 ms depth-2 cap.
- **T1200:** cooperative cancellation, 1200 ms cap; inner deadline is the depth-2 cap start + 1185 ms.
- **C1185:** no cooperative cancellation, 1185 ms depth-2 cap. Its cap starts at the same depth-2 `started` instant as T1200's inner deadline, so it is the matched-effective-work reference.

All three use `include_root_gen_in_cap=false`; record root generation wall separately so no interpretation treats it as part of this cap. Also run a 3,600,000 ms no-deadline parity check on each fixture: identical root support, exactly `support × 64` full trials per arm, same selected action, and no interruption/cap.

## Measures, gates, and lifecycle

Record root support and IDs, ceiling (`support × 64`), per-root visits, scheduled/full/fallback trials, legal selected action, wall, cap overrun, cap-hit/interruption flags, root-movegen time, and cap-meter elapsed. Integrity: same nonzero support across arms; ceiling exact; actions legal; `full + fallback <= scheduled <= ceiling`; no-deadline parity passes; and T1200 ≤1320 ms on every timed repetition. Report T1200−C1185 completed-trial differences and T1200−C1200 wall/work differences by phase; no strength claim. Clock-path KEEP only if all integrity gates pass and T1200 meets its wall bound; disclose measured work differences. Failure means scoped revert of M-1039-owned source hunks.

Runner writes append-only flushed progress per completed arm; final JSON follows all repetitions. On interruption, retire the whole local fixture cohort, preserve progress, make no inference, and require a newly registered cohort. M-1038 remains held.
