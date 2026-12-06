# M904 preregistration: cached ranker × decision-budget factorial screen

**Registration time:** 2026-11-30 05:31 UTC. **Status:** preregistered development screen; not a promotion study.

## Motivation and question

M900 found that cached one-pass ranking at a 400 ms cap used less thinking time but failed strength noninferiority against the 500 ms recompute control. This factorial screen separates the ranker change from the budget reduction. It asks whether caching helps at a fixed cap, how much strength the smaller cap costs under either ranker, and whether the combined package reproduces its M900 time/strength tradeoff. M900 seeds are not reused.

## Frozen arms

All arms use source-frozen Mitsake, NWL23, WESPA double going-out scoring, Macondo v0.13.9 `SIMMING_BOT`, the same seed and preserved initial agent racks/bag per cluster, four Macondo simulation threads, one serial Mitsake process, and identical settings except the two registered factors:

| Arm | Ranker | Total decision cap | Reserve |
|---|---|---:|---:|
| `recompute_500ms` | Previous comparator recomputing equity | 500 ms | 125 ms |
| `cached_500ms` | Cached one-pass `equity_score_union` | 500 ms | 125 ms |
| `recompute_400ms` | Previous comparator recomputing equity | 400 ms | 100 ms |
| `cached_400ms` | Cached one-pass `equity_score_union` | 400 ms | 100 ms |

Candidates/trials 12/16, depth-2 rollout cap 6,000 ms, uniform trial allocation, six-tile exact endgame threshold, native warm-up, and all remaining search settings match M900. Macondo and Mitsake use the same host. Opt-in diagnostics are enabled symmetrically in every arm: record each search rack, public view, candidate root identities, per-root visits/mean values, trial wall times, cap status, and selected root. Diagnostic work happens after native candidate evaluation; its measured overhead is applied equally to every arm and included in actual full-decision wall time.

## Design and execution

Reserve eight fresh seed clusters, 20297520–20297527. Each cluster runs two seat-swapped games in each arm (64 games total). Search-agent racks and ordered remaining bag are preserved across seat swaps and all four arms. Arm order rotates across clusters using the four cyclic orders, so each arm occupies each order position twice. Use one Linux Xeon Platinum 8573C cloud host, sequential execution, one Mitsake search process, four Macondo simulation threads.

The single runner verifies the source/tool/lexicon freeze, seedless preflight, all four configurations, all games complete, exact helper-call coverage and successful exit codes, rack/public-view/root-diagnostic completeness, seat-swapped rack/bag pairing, and identical initial-state fingerprints across arms. Stop at the first integrity failure, 1,900 seconds per arm, 7,600 seconds per cluster, or eight hours total. No retries, replacements, partial-cluster outcome inspection, or outcome-based stopping. Any integrity failure retires the block without outcome analysis.

## Registered analysis

The independent unit is the seed cluster. For each arm, average spread and Mitsake thinking wall over its two seat-swapped games. Report all cluster values and two-sided 95% Student-t intervals for these cluster-level contrasts:

1. Ranker at 500 ms: `cached_500ms - recompute_500ms`.
2. Ranker at 400 ms: `cached_400ms - recompute_400ms`.
3. Budget at recompute ranker: `recompute_400ms - recompute_500ms`.
4. Budget at cached ranker: `cached_400ms - cached_500ms`.
5. Interaction: (cached 400 minus cached 500) minus (recompute 400 minus recompute 500).
6. M900 package: `cached_400ms - recompute_500ms`.

Also report each arm's absolute spread, W/D/L, thinking wall, helper wall/CPU, Mitsake CPU, game wall, completed/fallback depth-2 trials, cap hits, deadline overruns, exact endgame solves/nodes, root candidate coverage and per-root utility diagnostics. For package noninferiority, report the one-sided 95% lower t bound and compare with -5 points/game. For the package's absolute strength, require mean spread ≥ +10 and the two-sided 95% lower endpoint >0. For package thinking time, sum full-decision wall by game, average within cluster, and report the paired cluster log ratio; gate requires one-sided 95% upper geometric ratio <0.90. These are screening gates only. All factorial contrasts are descriptive with intervals; no M904 result alone promotes a champion/default.

## Safeguards and limitations

Require at least seven valid clusters for analysis. Analyze once after all valid collection. Report the full per-game and per-cluster data and SHA256 manifest. The eight-cluster screen may be underpowered. Multithreaded SIMMING may be nondeterministic under fixed position/seed; log repeated same-position action diversity descriptively and do not claim common-random-number pairing beyond the verified initial rack/bag fingerprints. A failed strength gate is a no-go for the combined package. Passing gates only justifies a larger independent confirmation against the champion and applicable ladder. No change is authorized based on this screen.


## Collector corrections from retired blocks

M901 was retired because helper trace capture was not enabled. M902 enabled it, then exposed a stale opponent build label and exact-endgame telemetry schema assumption. M903 corrected those but required `exact_completed` to be true; valid bounded exact-solver records may be incomplete while still returning a chosen action. M903 therefore stopped on the first such record. M904 accepts either boolean completion state while checking nonnegative typed node/time fields and the same selected move/rack consistency. No outcome analysis was performed on M901–M903. M904 uses a fresh seed range and independent source freeze.
