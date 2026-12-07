---
title: Score-origin candidate reverted; opening depth-two baseline gate fails
audience: agent
agent_load: default
date: 2026-12-06
---

# Score-origin no-span-vector cycle: fail before benchmark

## Candidate and rollback

Cursor changed only `mitsake/scrabble_native/src/score.rs`: `collect_scored_span` returned `(fixed,start)` / `(start,fixed)` directly instead of allocating a full position `Vec`. Focused Rust scoring tests passed **8/8**. Full Rust passed **140 passed, 4 ignored**; release maturin build passed.

The source change was restored with `git restore --source=HEAD -- mitsake/scrabble_native/src/score.rs`. `git diff --exit-code HEAD -- mitsake/scrabble_native/src/score.rs` passed. The release extension was rebuilt from that committed source. Do not attribute any benchmark effect: no bundle was frozen and no benchmark ran.

## Full pytest gate

Command used for the full run: set `SCRABBLE_NATIVE=1`, `SCRABBLE_ENGINE=rust`, then `mitsake/.venv/Scripts/python.exe -m pytest --tb=line --override-ini addopts= -q`.

Result: **1,612 passed, 1 skipped, 2 failed** in 676.44 seconds.

1. `test_ops_dashboard_state::test_parse_tasks_active_loop_phase` failed because `AGENT_CURRENT.md` exposed only two slash-separated LOOP segments while the current test expects three. The third segment (`SCORE_ORIGIN_NO_SPAN_VECTOR`) was added, preserving the todo phase in segment two; a focused rerun of that test passed.
2. `test_depth2_equity_gate::test_depth2_equity_gap_gate_skips_depth2_on_opening` failed at `assert baseline.last_stats.depth2_trials_full > 0`. Observed `depth2_trials_full=0`, `simulations=8`, `opponent_reply_generations=9`, `reply_seconds=1.3371`, `wall_seconds=1.4773` against a 1,200 ms rollout cap.

After restoring `score.rs` and rebuilding the committed native baseline, this test was rerun with `SCRABBLE_NATIVE=1` and `SCRABBLE_ENGINE` unset. It failed again: `depth2_trials_full=0`, `simulations=8`, `opponent_reply_generations=9`, `reply_seconds=1.9278`, `wall_seconds=2.0842`. The route metadata test passed after the three-segment correction. The current `search.rs` SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` matches the prior fused-word-score frozen input, whose full suite had passed. This points to a timing-sensitive baseline gate; it does not establish a score-origin regression.

## Disposition and next action

- Mark `score-origin-no-span-vector` **FAIL / REVERTED before benchmark** because the full test gate failed.
- No seed rows were reserved. Proposed paired seeds `20298715`–`20298754` and supplemental seeds `20298755`–`20298794` remain unused.
- Do not weaken or skip the depth-two assertion. Audit reply-generation time in the native call path and determine why a 1.2-second budget yields zero full trials on this opening before another optimization cycle.
