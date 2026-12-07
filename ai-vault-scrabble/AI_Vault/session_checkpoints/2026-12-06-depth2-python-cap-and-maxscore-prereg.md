---
title: Python opening-cap baseline diagnosis and deferred max-score preregistration
audience: agent
agent_load: default
date: 2026-12-06
---

# Diagnosis

One focused pytest invocation ran both `test_depth2_equity_gap_gate_skips_depth2_on_opening` and its `_rust` sibling with `SCRABBLE_NATIVE=1` and `SCRABBLE_ENGINE` unset. The Python test failed at line 46: `depth2_trials_full=0`, `simulations=8`, `opponent_reply_generations=9`, `reply_seconds=1.3330432`, `wall_seconds=1.4674813`. The Rust sibling passed. `mitsake/tests/conftest.py` forces the non-`test_rust_*` module to Python search; the Python cap starts before root generation. Native best-play movegen is synchronous, so a reply can exceed the remaining cap before control checks the deadline. The resulting incomplete trial is discarded and remaining work is depth-1 fallback. This is not a missing counter increment. Do not weaken the timing assertion.

# Next cycle

Preregistered `maxscore-deferred-materialization`: in `movegen.rs`, score candidates first and materialize a complete placement only for a new max or tie, delegating exact tie order to the existing comparator. This targets the expensive native reply path without changing search policy or cap semantics. Details and fixed gates are in `experiments/BENCH-maxscore-deferred-materialization-preregistration.md`.

## Candidate outcome

Cursor implemented deferred full-move materialization in `movegen.rs`; Rust passed **140 passed, 4 ignored** and release maturin passed. Full pytest failed only the same Python opening-cap assertion (**1,613 passed, 1 skipped, 1 failed**; 0 full trials, 9 replies, 1.664747s reply, 1.841949s wall). The candidate was not benchmarked and cannot be called faster or slower from these data. Restored only `movegen.rs` and rebuilt the baseline extension. The preregistration records FAIL / REVERTED.

## Restored-baseline one-off profile

Cursor wrapped the two move-generation functions in memory during one ungated Python `SearchAgent.choose` call with `SCRABBLE_NATIVE=1`. The call sequence was one native `generate_plays_best` at **1.305614s**, followed by eight native `generate_plays_max_score` fallbacks totaling **0.013250s**. `root_gen_seconds=0.448055`, `reply_seconds=1.318900`, `wall_seconds=1.878227`, full trials 0, fallbacks 8. This is one timing sample, not a benchmark. No files changed. The best-reply call alone exceeds the 1.2s cap; optimizing root generation alone would not clear this instance. Historical M-347–M-349 best-only GADDAG variants missed their speed gate, so do not repeat that family.

Next action: select a search/evaluation target outside the failed local reply-generator variants. Proposed seed blocks `20298715-20298754` and `20298755-20298794` remain unreserved and unused. Preserve all unrelated worktree edits.
