# M1271: score-guard strength comparison against Macondo

Date: 2026-12-21

## Question and arms

Does Mitsake's production score-sacrifice guard improve competitive results
over the same native depth-one 6x4 policy with the guard disabled, against a
pinned serious Macondo opponent under equal per-decision clocks? M1270 passed
its prospective held-out decision-value gate. This is a new external match
comparison; it is not a champion promotion.

- Control: SearchAgent score-sacrifice guard disabled
  (`--search-allow-score-sacrifice`).
- Treatment: current champion policy with the guard enabled (default).
- Both: Rust, NWL23, WESPA, six equity candidates, four depth-one trials,
  exact endgame enabled at the existing threshold, four SearchAgent workers,
  2,000 ms total decision limit with 20 ms reserve and cooperative movegen.
- Opponent: local Macondo Zig v1.0.8 `go auto`, SIU model `macondo-tf`, four
  threads, one ONNX thread, 2,000 ms move time. The exact executable and data
  hashes are recorded in the pre-invocation freeze.
- Hardware: AMD Ryzen 7 PRO 8840HS, 8 physical cores / 16 logical processors,
  29.7 GB RAM, Windows x64. Both engines share this host and are limited to
  four configured search workers/threads.
- Each arm plays 80 games over 40 seat-swapped clusters. Both arms use the
  same fresh seed block; adjacent games share each cluster seed, with seats
  swapped and SearchAgent racks preserved.
- Thinking time is summed over completed actor `choose` calls per game;
  SearchAgent and Macondo totals are reported separately. Macondo's decision
  wall includes SIU IPC and parsing. Helper watchdog time is not substituted
  for thinking time.

## Outcomes and analysis

Primary: per-cluster match-point difference (guarded minus unguarded), where
each seat-swapped game's result is 1/0.5/0. The 95% percentile interval uses
20,000 paired cluster bootstrap resamples. Report each arm's W-D-L and match
points, paired mean spread difference and its 95% cluster-bootstrap interval,
and game-total SearchAgent/Macondo thinking time.

For a supported external strength signal, require the paired match-point
interval lower bound > 0 and the guarded arm's mean spread advantage at least
8 points with its interval lower bound > 0. This threshold is prospective and
will not be changed after outcomes. Any integrity, replay, seed, or clock
failure stops the entire panel; no outcomes are analyzed and the official seed
block is permanently retired. No missing metric is treated as a pass.

No default or champion registry change follows from this panel. Even a pass
requires the separate existing champion-adoption process for any future
default change. This one Macondo configuration does not establish superiority
over other Macondo rungs, MAGPIE, Quackle, or every benchmark.

## Seeds and run order

Fresh official block: base seed **20302787**, 40 seat-swap clusters, covering
20302787-20302826. It is reserved in `docs/plan/benchmark-seeds.md` before any
smoke or official match. Run both seedless arm smokes, verify legal replay,
freeze exact source/dependency hashes, and check all official outputs absent.
Immediately before the first official arm, mark the seed row
`INVOKED_RETIRED`. Run control once, then treatment once, with no interim
outcome inspection. Consume only after both arm audits and paired analysis
succeed.

## Integrity and reproducibility artifacts

Record arm JSON, durable progress JSONL, actor decision JSONL, stdout/stderr,
exit status, independent legal replay audits, source/dependency freeze, paired
summary, and results markdown under this experiment. Seedless smoke uses
12710803 (two seat-swapped games per arm) and is never an official seed.
Preflight amendment 01 documents the corrected audit metadata field mapping
and preserves the initial failed seedless audit; official gates are unchanged.
