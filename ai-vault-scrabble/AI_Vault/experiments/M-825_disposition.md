# M825 disposition: shared cross-mask stuck scan

**Outcome: registered runtime and same-depth parity gates passed. This is an exactness/runtime result only, not a strength result or promotion candidate.**

## Integrity

- Reused one packed board cross-mask vector per conservation-aware greedy-leaf position for current-player legal generation and the treatment's opponent singleton-playability scan. The full-generation conservation control remains unchanged; multi-tile-only faces still use exhaustive opponent move generation.
- Release build passed. Focused native tests passed for supplied-mask action parity, M823 cross-set exact-zero/fallback, and M822 fraction/cache arithmetic. Ten focused Python bagless tests and M825 preflight passed. Leaf-value telemetry was present before capture.
- Eight eligible bagless states were captured from fresh seeds `8250101-8250108`. All 16 selected moves were legal and preserved tile invariants. All eight pairs completed at the registered widths/caps, with no fallback.

## Frozen diagnostic result

- Same-depth completed: **8/8**, with identical selected action and native value in all eight pairs.
- Geometric paired treatment/control process CPU ratio: **0.8585**, a 14.1% reduction, clearing the preregistered <=0.90 gate.
- Median completed depth: **6/6**; fallback counts: **0/0**.
- Treatment wall ratio was directionally similar, but CPU was the registered primary cost metric.

This verifies an exact, practical local optimization under the measured 7-10 total-rack-tile bagless stratum. The result does not establish that conservation improves move quality, general competitive strength, or strength per equal whole-game compute.

## Post-run audit and next work

An inspection after the frozen run found the mask-sharing helper did not preserve `MovegenDeadlineGuard(None)` around all legal-action generation paths. M825's actual non-interrupted cohort outputs and same-depth values were identical, but the guard behavior is a separate compatibility invariant. The helper was corrected after the M825 freeze and must be retested under a new source freeze before any broader use. Do not modify or rerun M825 artifacts or seeds.

**Post-freeze regression (2026-11-22): PASS.** A new source freeze is recorded in `M-825_deadline_guard_freeze.json`. The focused test `m825_nested_exhaustive_generation_restores_outer_deadline_guard` passed (1/1): both legal-action helpers returned a complete set under a nested expired deadline, the outer guard remained uninterrupted during the nested call, and direct move generation observed the restored expiration. This validates only the guard compatibility correction; it does not change M825's frozen strength/runtime result or authorize reuse of its local seeds.

M822/M824/M825 root-stuck diagnostics found zero opponent stuck score on each sampled root. The next highest-information step is a preregistered adversarial position search for reachable bagless states with positive opponent stuck score and a measured conservation-on/off decision difference, with development and held-out partitions. This tests whether the valuation mechanism has a relevant state regime before spending on any strength claim. Any full-game panel remains blocked by M796, and M815 cloud/NWL23 rights remain unresolved.

Pinned source: [Macondo v0.13.9 `heuristics.go` at commit 8a2a24b](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go). GPL-3.0 mechanism reference only; Mitsake code was independently written.

No official seed, Macondo call, full game, cloud transfer, champion/default change, or promotion occurred. Artifacts: `external_runs/M825/`.
