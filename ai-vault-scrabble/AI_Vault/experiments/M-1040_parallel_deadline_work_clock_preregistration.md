# M-1040 — inner movegen deadline work/clock diagnostic

**Registered before formal profile, 2026-12-13.** Local only; no games, Macondo, official seeds, default changes, or M-1038 invocation. M-1039 remains **DIAGNOSTIC_GATE_FAILED**; this is a new diagnostic, not a change to M-1039's criteria or result.

## Question and arms

Does parallel-inner-movegen cooperative cancellation preserve complete-trial accounting and reduce cap overrun when the two arms have the same internal movegen cutoff? Does its reserved 15 ms reduce useful trial throughput under the same nominal 1200 ms outer cap?

All arms use 12 candidates × 64 trials, depth 2, equity-score union, score reply, spread, legacy transition/utility, uniform allocator, parallel inner movegen, one root worker, and 1200 ms nominal cap unless stated.

- **C1200:** cooperative deadline off; cap 1200 ms.
- **T1200:** cooperative deadline on; cap 1200 ms, worker deadline is 1185 ms because native code reserves 15 ms for final ranking.
- **C1185 matched-effective comparator:** cooperative deadline off; cap 1185 ms. This matches T1200's inner cutoff; its shorter outer limit is disclosed and its wall is reported separately.

## Disjoint smoke and frozen fixtures

The preliminary disjoint smoke used seeds 10400037/47/57 and is recorded in `M-1040_smoke_10400037.json`; it is retired and excluded from the formal profile. It verified actual root support × 64 equals the maximum scheduled work (support 16, 18, and 15; budgets 1024, 1152, and 960) and matched arm support on each fixture. A cold first call exceeded the cap and is excluded from clock comparisons; both arms will be warmed before formal pairs.

Formal fresh local fixtures: **10401007** early (4 greedy plies), **10401017** mid (10 plies), **10401027** late (greedy until bag 7–14, max 100 plies). Search RNG per paired replicate is `fixture_seed ^ (0x10400000 + replicate_index)`; share within each three-arm replicate, with replicate indices 0–3. Four repeats per position; independently seeded deterministic order shuffle (`10400039`) each repeat. No replacement if a fixture misses its frozen phase.

## Measures and decision

Record public-position digest, bag count, root support, allocated ceiling (`root_support × 64`), per-root visits, completed full trials, fallbacks, cap hits, movegen interruption, action/legal status, total root wall, and cap overrun against each arm's configured cap. Warm one call in each arm per position before recorded repeats.

Integrity gates: all arms have identical nonzero root support per position; allocated ceiling equals support × 64; all actions legal; full trials + fallbacks do not exceed allocated work; deterministic Rust tests confirm interrupted generation is incomplete and never a pass. T1200 treatment wall must be ≤1320 ms on every recorded repeat. Report paired T1200–C1185 completed-trial differences and paired T1200–C1200 wall/work differences, with mean and range by phase. These three positions are diagnostic only and cannot establish strength or authorize a champion/default change. A clock-path KEEP requires all integrity gates and treatment cap bound; if met, retain the opt-in, with measured work cost disclosed. A gate failure means scoped-revert the M-1039-owned implementation hunks; preserve this profile and baseline evidence.
