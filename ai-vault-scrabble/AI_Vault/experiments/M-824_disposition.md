# M824 disposition: cross-set stuck-scan runtime replication

**Outcome: exact same-depth behavior supported on this diagnostic cohort; registered CPU improvement gate failed. No strength inference.**

## Integrity and exactness

- The collector repair added explicit `bagless_horizon_value` telemetry and preflight checked the field. Release extension build passed; three focused native tests passed (M822 fraction/cache fixtures and the M823 cross-set singleton/fallback case); all 10 focused Python tests passed; preflight passed without search/Macondo calls.
- Eight eligible states were captured from local seeds `8240101-8240109` (`8240104` was ineligible). All 16 arm actions were legal and preserved tile invariants. There were seven same-depth pairs, and actions plus returned values matched in all seven. The treatment reached depth six vs five in the remaining pair. Fallbacks were 0/0.
- This supports the checked same-depth computation on these states; it is not a proof for all board/rack combinations. The native fixture specifically covers cross-set early exit and a multi-tile-only face that must fall back.

## Frozen runtime result

The geometric paired treatment/control process-CPU ratio was **0.9687** and the paired wall ratio was **0.9692**. Both miss the preregistered <=0.90 CPU gate. Median completed depth was 6.0 treatment vs 5.5 control; no fallback increase. Thus the scan has a small descriptive runtime benefit and allowed one more completed depth under equal caps, but it does not clear the practical efficiency threshold.

Post-run root-only diagnosis found the fast-path sufficient condition held on seven of eight states. This does not count actual activation at every greedy leaf. Per-state CPU ratios ranged from 0.826 to 1.118, showing substantial workload sensitivity. The mechanism is correctly structured to fall back to full generation whenever a scored face lacks a singleton placement, preserving multi-tile-only playability.

## Interpretation and next action

M823's collector failure was instrumentation-only and produced no analyzable outcome; its seed cohort remains retired. M824 used a separate preregistration and fresh seed block.

The cross-set shortcut alone saves about 3% geometric CPU, below the 10% registered gate. One likely avoidable cost is recomputing packed cross masks: the greedy leaf generates legal actions for the player on turn, then the conservation fraction path scans the same board and rebuilds the same board-only cross masks. M825 preregisters sharing that exact per-board mask computation within a leaf, while preserving the full-generation arm and exact fallback. It will use a new cohort and retain the M824 gates. This is a performance hypothesis only; no strength result is implied.

Macondo's pinned primary implementation is [`heuristics.go` at commit 8a2a24b](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go). The cross-set shortcut is independently implemented; no GPL source was copied.

No official seeds, Macondo calls, full games, cloud transfer, champion/default changes, or promotion occurred. M796 full-panel host stop and M815 cloud/NWL23 rights boundary remain.

Artifacts and reproduction: `external_runs/M824/`; from `mitsake/`, run `scripts/m824_cross_set_stuck_scan.py --preflight`, then `scripts/m824_cross_set_stuck_scan.py` once. Do not reuse the fresh M824 states for confirmation.
