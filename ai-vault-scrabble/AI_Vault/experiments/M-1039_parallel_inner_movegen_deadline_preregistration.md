# M-1039 — cooperative deadlines in parallel inner movegen

**Status:** registered 2026-12-13 before implementation/profile. Local diagnostic only; no Macondo, official seeds, or default changes.

## Hypothesis

When `search_depth2_parallel_inner_movegen` and the existing `search_cooperative_movegen_deadline` are both enabled, copying the absolute deadline into each parallel movegen worker will stop excess GADDAG traversal. If any reply/response generation is interrupted, its containing depth-2 trial must be discarded as incomplete; an incomplete scan cannot be treated as a legal pass or folded as a utility. Default behavior stays unchanged when either opt-in is disabled.

## Frozen arms and fixtures

Same Rust search configuration in both arms: `rollout_depth=2`, 12 candidates × 64 trials, `equity_score_union`, max-score reply, spread objective, legacy transition, uniform allocator/rack, `parallel_inner_movegen=true`, `include_root_gen_in_cap=true`, one root worker, no partial-rack/paired-trial sampling, exact endgame threshold 6.

- Control: `cooperative_movegen_deadline=false`.
- Treatment: `cooperative_movegen_deadline=true`; parallel lanes inherit the absolute movegen deadline and interrupted trial values are rejected.
- Fresh deterministic fixtures: seeds **103910007**, **103910017**, **103910027**. Greedy warm-up: early **4 plies**; mid **20 plies**; late until bag **7–14** (maximum 100 plies). Record full public-position digests and actual bag/rack counts; fixture failure retires that fixture without replacement after seeing outcomes.
- Search seed: `fixture_seed ^ 0x1039A000`.

## Measures and gates

**No-deadline matched-work parity:** repeat both arms with a **3,600,000 ms** cap. Require legal selected actions, no root/depth-2 cap or interruption, exactly **768** full trials per arm, and selected-action parity on all three positions. This checks that an unexpired deadline changes no search behavior.

**Bounded-time diagnostic:** on the same three frozen positions at **1200 ms**, record per arm: full depth-2 trials, incomplete/fallback trials, cap hits, deadline-interrupted movegen calls, root-movegen interruption, selected action/legal status, elapsed wall, cap overrun, and peak worker completion after interruption where instrumentable. Require all selected actions legal, no interrupted trial counted full, no incomplete generation represented as pass, and treatment wall ≤ **1320 ms** per root on every position. Compare full trials and fallbacks descriptively; this three-position diagnostic is exploratory and cannot claim strength or justify a default.

## Implementation constraints

Reuse `MovegenDeadlineGuard`; propagate an absolute `Instant`, not a duration recomputed in workers. Each worker reports interruption to the parent thread. Check interruption immediately after opponent-reply and own-response movegen, return the established incomplete-trial result, and do not apply/score a partial move. Keep normal no-deadline APIs exhaustive. Focused Rust tests cover no-deadline parallel/serial parity, worker deadline inheritance, deterministic cancellation, and trial rejection; focused Python tests cover route/runner integrity.

## Artifacts

Runner and results: `mitsake/scripts/m1039_parallel_inner_movegen_deadline_diagnostic.py`, `M-1039_profile.json`, and `M-1039_closeout.md` in this directory. All measurements are local; M-1038 **20301475–20301514** remains reserved and held.
