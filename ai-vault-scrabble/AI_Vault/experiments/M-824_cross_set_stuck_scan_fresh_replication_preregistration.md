# M824 preregistration: fresh cross-set stuck-scan runtime replication

**Status:** preregistered after M823's collector failed before paired outcome recording. M824 uses a fresh seed block and corrected value telemetry; it is not a rerun or reuse of M823 data. Default-off research path.

## Hypothesis and frozen mechanism

The cross-set early exit is exact and reduces conservation-leaf overhead: scan legal singleton placements using board anchors and intersected packed cross masks. If every positive-score opponent-rack face has a singleton legal placement, return stuck fraction zero without full-rack move generation. Otherwise use the existing exhaustive full-rack placement scan, preserving tiles playable only as part of longer words. Preserve M822's full-generation implementation as control; this is an independently written Rust mechanism based on pinned Macondo v0.13.9 source at commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, not copied code.

On eight fresh eligible states, require exact same-depth action/value parity, geometric paired process-CPU ratio <=0.90, no lower median completed depth, and no increased fallback count. A fraction mismatch or same-depth value/action mismatch is a correctness failure. Failure of the CPU/depth/fallback gate rejects this optimization at these settings. No strength inference.

## M823 collector failure and repair

M823's release build, native shortcut/fallback fixture, focused Python tests, and preflight passed. On its first fresh state, both arms returned legal moves, but the collector raised `KeyError: 'value'` while building the paired row. The runner incorrectly expected a value field not present in SearchStats. No Macondo calls occurred and no outcomes were analyzed. Retire all states and seeds from block `8230101-8230120`; do not retry or reuse any M823 artifacts as observations.

M824 adds an explicit optional `bagless_horizon_value` SearchStats field and records the native returned value. Preflight must verify that the collector can read the field and instantiate both arms before capture. This is instrumentation only; the candidate algorithm, thresholds, runtime caps, and gate remain unchanged.

## Correctness and evaluation procedure

- Cross-set unit tests compare the singleton cross-mask scan against exact one-tile move generation and verify a multi-tile-only legal face triggers fallback. Preserve empty-board one-letter handling, both orientations, duplicates, blanks, and zero-score racks. Cached and uncached fraction score pairs must agree.
- Release build and focused Rust/Python tests pass; M824 preflight verifies value telemetry for both arms and makes no search call.
- Capture exactly eight legal bag-empty positions with 7-10 combined rack tiles from local seeds `8240101-8240120`, using the existing M816/M821 greedy depletion. Capture cap 300s; no replacement or range expansion.
- Control: width24, conservation enabled, full-generation stuck fraction. Treatment: same configuration with cross-set early exit. Both use one worker, same SearchAgent seed per pair, same candidate pool, and 6,000ms cap; alternate arm order.
- Require eight complete legal pairs. Record actions, native value, depth, nodes, fallback, wall, CPU, seed, and same-depth value/action parity. Gate: same-depth parity; geometric CPU ratio <=0.90; median depth not lower; fallbacks not higher. Report all state-level results, no p-value or strength claim.

## Resources, boundaries, and reproduction

Local Windows only, <=20 capture seeds/300s, <=16 Mitsake decisions x 6s, <=600s runner total. No Macondo calls, official seeds, cloud, full games, champion/default changes, or promotion. M796 full-panel host stop and M815 cloud/NWL23 rights boundary remain.

Reproduce from `mitsake/`: `scripts/m824_cross_set_stuck_scan.py --preflight`, then run that script once. Refuse overwrite; artifacts go under `AI_Vault/external_runs/M824/`. M823 source/artifacts remain immutable historical evidence of a collector stop.
