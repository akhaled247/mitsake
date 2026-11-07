# Session 166 — EX-272 audit, early stop, and next route

## EX-272 disposition

The initial paired screens on `20265856-20265860` completed but were invalid as a matched-compute comparison. `equity_score_union` returned more roots than the requested 12. WU-UCT completed 46,080 jobs across 60 search decisions; fixed control completed 63,859 across 58. Mean search compute differed by 37.4%, and control had three >100ms-late returns. Initial means were treatment −34.6 (95% CI −94.54..+25.34; 1–1–3) and control +18.2 (95% CI −12.32..+48.72; 3–0–2), but the paired comparison is diagnostic only. All ten games were replayed; replay MAD was 50.2 treatment and 9.0 control.

Before replacement code, fresh blocks were registered: paired screens `20265886-20265890`, conditional confirms `20265891-20265910`, and guardrail `20265911-20265915`. Both parallel root policies were corrected to truncate the shared ranked pool to exactly 12 roots before sampling or dispatch. A Rust-backed integration test verifies 12 roots, 768 total jobs, four-worker peak, and completed/fallback accounting for fixed and WU-UCT. Release build, focused tests, Rust scheduler test, and full pytest passed (507 passed, 1 skipped).

The corrected treatment began on seed `20265886` and completed three losses: −171, −16, and −64 (partial mean −83.7, 0–3). It started seed `20265889`, leaving six incomplete turns in the actual trace, then was stopped under the post-EX-239 early-stop allowance for a clearly harmful result. This is not a completed five-game screen or a formal crushed classification. The paired control was not run. Retire conditional confirms and guardrail unused; next fresh seed is `20265916`.

## Artifacts

- [EX-272 preregistration](../experiments/EX-272_wu_uct_parallel_root_preregistration.md)
- [EX-272 results](../experiments/EX-272_wu_uct_parallel_root_results.md)
- [M-296 WU-UCT survey](../experiments/M-296_unobserved_parallel_root_survey.md)
- Initial screen JSONs and actual turn traces under `experiments/bench-external/` and `experiments/traces/`
- Replay traces: `EX-272-initial-treatment-replay.jsonl` (120 turns) and `EX-272-initial-control-replay.jsonl` (125 turns)
- Corrected partial trace: `EX-272_treatment-screen-r1_20265886.jsonl`

M-297 is complete. M-298 surveys a distinct next mechanism under the owner-approved exploration lane. Rung 13 remains blocked; EX-182 remains the only promotion court. No champion change or commit.
