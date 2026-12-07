---
title: Paired native pre-screen preregistration — lane-anchor-mask
audience: agent
agent_load: optional
date: 2026-12-07
candidate: lane-anchor-mask
paired_base_seed: 20299015
paired_games: 40
supplemental_root_base_seed: 20299055
supplemental_root_games: 40
reservation: CONSUMED_KEEP
---

# Question and hypothesis

**Final status: KEEP under the preregistered internal frozen-heuristic gates.** Both registered seed blocks are consumed. No Macondo run or champion/default promotion.

Can max-score scan-line legality checks replace per-placed-tile global `HashSet<(row, col)>` anchor membership with a precomputed 15-bit mask for that scan lane, increasing legal-play throughput and reducing paired game wall time while preserving all plays, scores, outcomes, and spreads?

This is a representation-only change in `scan_line_inner`. Build the mask once from its already sorted `anchor_indexes`; test each newly placed tile's lane index. Preserve the empty-board `(CENTER, CENTER)` predicate exactly. Do not change starts, traversal, deduplication, scoring, move ordering, search, evaluation, or runtime settings.

## Source and semantic basis

Every placed coordinate in a scan is produced by `coord(fixed, index, horizontal)`. `MovegenBoardContext::new` builds that lane's sorted index vector by filtering `0..BOARD_SIZE` against the same global anchor set. The mask has bit `i` iff `i` is in that vector; valid indexes are 0–14. Testing every placed cell is equivalent to the current global set lookup. The focused Rust test checks both orientations, endpoints 0/14, multiple anchors, empty-board center, edge hooks, blanks, cached and uncached generator counts. Do not impose a leftmost-anchor emission rule.

The count-only after-one-greedy diagnostic found 2,218 `covers()` evaluations (406 accepted, 1,812 rejected), and the false records made 5,756 HashSet membership checks. This is operation-count context only; expected gain is modest and unmeasured. The failed start-reach and compact-dedup cycles are not combined or repeated.

## Frozen bundles and source attribution

- Baseline ZIP: `BENCH-lane-anchor-mask-baseline.zip`, SHA-256 `4fe1e679b552caea30e6da152b49066cca356337bd4b5d45f4776f2b94e18a06`.
- Baseline sidecar SHA-256 `67bb770b7fbd8ffcb5e4ae1c9b3462f05a31617a3a10068b2a6aa42634ed5bd5`.
- Baseline native `.pyd`: `4875ef4f22196173e82f2442ab6a3d267a2e1e401241c0a65853c639f90b0b26`.
- Candidate ZIP: `BENCH-lane-anchor-mask-candidate.zip`, SHA-256 `c66d166ee7c891cc865824496a09c3e840f309a82be710012a3e10e95ef6361c`.
- Candidate sidecar SHA-256 `19760f6f7b4c17e836844454437a57f36b26f8dd4c477c11bcf68f1ba8411917`.
- Candidate native `.pyd`: `6223f712a3d3589aa1d7a0fb6ab9bdf62da15caad118844327aa5ad7d1a13562`.
- ABI both arms: `cp313-win_amd64`. `require_native_only_bundle_delta` passed: 149 members, 148 non-native members byte-identical, only the native `.pyd` differs. Candidate PDB was replaced **inside the ZIP only** with baseline PDB bytes; the live candidate `.pyd` was not changed.
- Compile-input delta: exactly `scrabble_native/src/movegen.rs`; baseline SHA-256 `2399700214c34a8ce864e7594b16ad0324101daa4b8befcdca84230ed699d53a`; candidate SHA-256 `87fdb56a27551b38becccaa15b6b96c337477455cb74239a3d5e3ee48e3f5573`. The other 20 compile inputs match.
- Both extensions are feature-off release builds. Candidate `max_play_score_profiled` is absent. Full bundle and snapshot provenance: `session_checkpoints/2026-12-07-lane-anchor-mask-baseline-snapshot.md` and `session_checkpoints/2026-12-07-lane-anchor-mask-candidate-snapshot.md`.

## Correctness gates completed before measurement

- Full native `cargo test`: **142 passed, 4 ignored**.
- Release `maturin develop --release`: passed.
- Full Mitsake pytest: **1,632 passed, 3 skipped**.
- Focused mask Rust tests: **2 passed**; feature-gated max-score profiler parity tests: **3 passed**.
- NWL23-specific 29/406 and 66/2392 parity positions were not in the Rust crate fixtures; they will be exercised by the paired runner's frozen after-one-greedy native movegen batches and the game arms.

## Frozen environment and commands

Windows host, CPython 3.13 amd64, Rust native engine, local NWL23 lexicon, WESPA double, frozen heuristic opponent, six candidates × four trials, max-score reply evaluation, legacy rollout, rollout depth **1**. Same configuration and fresh game seeds in both isolated arms; alternating starter, baseline starts on even game indexes. No Macondo, no champion/default change, no NWL23 transfer.

Paired keep/revert court, 40 games:

```
python3 benchmarks/paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-lane-anchor-mask-baseline.zip --candidate-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-lane-anchor-mask-candidate.zip --base-seed 20299015 --games 40
```

The runner measures 20 paired legal-play timing batches (three warmups and 20 timed generations per batch) and reports per-game outcomes, spread, and wall time. It validates bundle isolation, seed lifecycle, source attribution, ABI, and identical non-native members before invoking arms.

Supplemental literal `benchmarks/benchmark.py`, 40 games, descriptive only:

```
mitsake/.venv/Scripts/python.exe benchmarks/benchmark.py --base-seed 20299055 --games 40
```

This reports standalone Moves/Sec and `score_rate`/spread versus the frozen heuristic. It is not a paired comparison, not Win Rate vs Macondo, and cannot override the paired gate.

## Preregistered keep/revert criteria

Keep only if **all** are satisfied:

1. Full Rust and Mitsake pytest gates pass on the exact candidate source/runtime.
2. The paired runner exits 0, all metrics are present, ABI and source attribution are valid, exactly `movegen.rs` differs as declared, and all 148 non-native members match.
3. Candidate and baseline have identical outcome and spread for all **40/40** paired games; no score-rate regression.
4. Paired legal-plays/sec geometric ratio has two-sided 95% Student-t CI lower bound **> 1.00**.
5. Paired game-wall geometric ratio has two-sided 95% Student-t CI upper bound **< 1.00**.

Otherwise mark **FAIL / REVERTED** and record the exact failed check. Restore only this cycle's lane-mask hunk and its two test additions in `movegen.rs`; preserve profiler instrumentation, all other user changes, and all artifacts. Do not use `git reset --hard`. A missing metric is failure. No default/champion promotion follows this internal frozen-heuristic pre-screen.

## Seed reservation

- Paired block `20299015`–`20299054`, 40 games: **CONSUMED**.
- Supplemental root block `20299055`–`20299094`, 40 games: **CONSUMED**.
- Next unused official seed after these blocks: `20299095`.

## Results

The exact paired command exited **0** on seeds **20299015–20299054**, with **40** complete pairs and **20** movegen batches. Summary `BENCH-paired-prescreen-20299015.json`; arms `BENCH-paired-prescreen-20299015_40games_baseline.json` and `BENCH-paired-prescreen-20299015_40games_candidate.json`.

- Legal plays/s: baseline **211408.2047**, candidate **238629.3038**; geometric ratio **1.1292565**, 95% CI **[1.0471384, 1.2178144]**. Arithmetic delta **+27221.0991**, 95% CI **[+11643.5867, +42798.6115]**.
- Paired game wall: geometric ratio **0.9825493**, 95% CI **[0.9740156, 0.9911577]**; mean delta **−0.1993405 s/game**, 95% CI **[−0.2941490, −0.1045320]**.
- Outcomes and spreads matched **40/40**. Both arms: **29-11-0**, score_rate **0.725**, mean spread **+24.075**. Paired score-rate/spread delta **0**, CI **[0,0]**.
- All preregistered bundle, source-attribution, correctness, throughput, wall, and outcome checks passed. **KEEP** this isolated implementation. Internal frozen-heuristic screen only; no Macondo evidence and no champion/default promotion.

Supplemental root harness `benchmark.py` exited **0** on separate seeds **20299055–20299094**: Moves/Sec **324784.4107**, frozen-heuristic score_rate **0.425** (**17-23-0**), 95% CI **[0.2698499, 0.5801501]**, mean spread **−8.875**, 95% CI **[−37.9403, +20.1903]**. Descriptive only; it is not comparable to the paired native ratio and cannot override the paired result. Artifacts `BENCH-root-harness-20299055.json` and `BENCH-champion_vs_heuristic_20299055_40games.json`.
