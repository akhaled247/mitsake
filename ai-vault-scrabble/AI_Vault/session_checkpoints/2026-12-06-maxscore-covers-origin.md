---
title: Seedless max-score covers-passing origin diagnostic
audience: agent
agent_load: default
date: 2026-12-06
---

# Count-only diagnostic; no algorithm change

The `maxscore-profile` feature captured each record that passed `covers()` on the same after-one-greedy `generate_plays_max_score` fixture used by the prior exact-count checkpoint. For each hit it retained lane orientation, fixed lane, walk start, leftmost placed index/coordinate, leftmost covered anchor, and canonical placement key, then emitted aggregate multiplicity and category counts. Capture is feature-gated; default move generation and scoring were unchanged. No seed, benchmark, or match was used.

## Exact result

- Profile parity: max score **29**, legal count **406**.
- `record_calls`: **2,219**.
- `covers_eval_calls`: **2,218**; the empty placement short-circuits before calling `covers()`.
- Covers-passing records: **406**.
- Unique canonical keys among accepted records: **406**; multiplicity histogram **`{1: 406}`**.
- Opposite-orientation single-tile records: **0**.
- Same-lane extra-start records: **0**.
- Leftmost placed square differs from leftmost covered anchor: **162**.
- Ambiguous/unclassifiable records: **0**.

Therefore the **1,812** covers-false evaluations (not 1,813) are the unclassified rejected paths; the remaining one callback is the empty-record short circuit. There are no post-covers duplicate keys in this position. The 162 geometry cases show that emitting only when the leftmost new tile equals the leftmost covered anchor would omit legal plays here.

This is one fixture, not a global proof that duplicates never occur or that a pruning predicate is safe. Do not implement or benchmark a uniqueness rule from these counts. Next diagnostic, if pursued, is a count-only classification of covers-false origins to locate where the walk first becomes unable to cover an anchor.

## Validation and runtime state

- `cargo check` (default) passed.
- `cargo test --features maxscore-profile maxscore_profile`: **3 passed**, 144 filtered.
- `pytest tests/test_maxscore_profile.py`: **2 passed, 1 skipped**.
- Seedless profile script on `after_one_greedy`: exit **0**, exact parity.
- `maturin develop --release` rebuilt the installed extension without `maxscore-profile`; `max_play_score_profiled` absent afterward.
- No full test suite or benchmark was run; this diagnostic does not support a Moves/Sec or win-rate claim.

## Correction to prior count wording

The prior checkpoint's phrase “Covers/dedup drop **1813**” was ambiguous. The supported interpretation is: **1,812** nonempty callback records fail `covers()`, one empty record skips the `covers()` call, and all **406** covers-passing records are unique before HashSet scoring. The earlier callback/eval totals themselves remain unchanged.
