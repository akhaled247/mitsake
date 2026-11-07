# M-304 — parallel GADDAG lane generation survey

**Date:** 2026-11-05. **Rung:** 13 remains blocked. **Status:** selected for EX-274 exploration.  
**EX-273 context:** fixed-budget Top-Two Thompson sampling did not pass its compute-match gate; this survey routes to a separate move-generation mechanism.

## Mechanism and source

Appel and Jacobson's Scrabble algorithm partitions move generation around board anchors; Gordon's GADDAG represents words bidirectionally so generation can start at an anchor and extend along a lane. See Research Index R-43 and Gordon's primary paper, [A Faster Scrabble Move Generation Algorithm](https://doi.org/10.1002/spe.4380240205). The transfer is to run independent `(orientation, fixed row/column)` lane traversals on separate Rust workers, then merge results in original lane order and deduplicate by stable placement identity. This is a clean implementation of coarse-grained parallelism over the existing generator; no source code or lexicon data is copied.

## Local audit

- `scrabble_native::movegen::generate_plays_all` currently loops sequentially over horizontal lanes, then vertical lanes, and accumulates all placements in one `ScanAcc`.
- `search_choose_depth2` generates the root play set before rollout allocation; the existing `root_gen_seconds` statistic measures this stage.
- `equity_score_union` can return more actions than the requested candidate count, and non-legacy root policies truncate before rollout scheduling. Candidate ordering must remain identical across serial and parallel generation, including tie cases.
- EX-232 tested incremental cross-mask maintenance and was ambiguous; EX-245 tested a board-context cache and was crushed with incomplete cache diagnostics. Lane-parallel generation is distinct from both and does not alter cross masks or context reuse.
- The EX-273 paired screen spent 2.25–2.88 seconds per search decision on average with a 6-second cap. Generation time and cap-hit reduction are measurable outcomes for this package; no strength gain is assumed from parallelism alone.

## Decision

EX-274 will enable parallel lane generation only for the top-level root play list. All search/evaluation rules and the 12×64 fixed rollout workload remain shared between treatment and control. Primary performance gate: at least 20% lower median root-generation time on the paired screen without any candidate-order mismatch. Report per-arm actual search time, cap hits, completed/fallback jobs, and paired spread with its 95% CI. A 5-game screen is discovery evidence only. If performance improves but the fixed workload has no strength evidence, route a separate fresh-seed package that spends the saved time on a preregistered search expansion; do not change the EX-182 promotion court.
