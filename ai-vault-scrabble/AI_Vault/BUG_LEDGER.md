# Bug ledger

No open defect in this ledger. B-003 and B-004 are fixed. The alpha-beta table in `solve_exact` still stores a cutoff value with no bound flag. Session 15 did not find a root move or `score_diff` that disagreed with full minimax inside one search. That question stays unresolved. It is not an open failure.

| ID | Status | Note |
| --- | --- | --- |
| B-001 | fixed before the match runs | `summarize` emitted `NaN` for a one-game series, which is not strict JSON. Intervals are now null when `n < 2`. The HY-001 and HY-002 files were already valid and were not rewritten. |
| B-002 | fixed 2026-10-12 | Native trie cache keyed only `(lexicon.name, lexicon.path)`. In-memory lists share `memory` / `None`, so `SCRABBLE_NATIVE=1` scored later lists with an earlier trie. Key became `id(lexicon)`. Regression: `test_native_trie_follows_each_lexicon_object`. Superseded in part by B-004: `id()` can be recycled. |
| B-004 | fixed 2026-10-13 | `id(lexicon)` is reused after garbage collection, and `BoardGenContext` was still keyed by `(name, path)`. Two `memory` lexicons shared cross masks: after `AT`/`TA`, lexicon `AA` still saw the `A` bit clear on the square above a board `A`. Full native `pytest` then reported opening max-score count 8 against Python's 872; the same test passed alone. Key is now `Lexicon.cache_token()`, used by the native trie, the board-context cache, and `solve_exact`'s table. `test_cross_masks_follow_each_memory_lexicon`. |
| B-003 | fixed 2026-10-12 | `_legal_actions` now returns generated plays and then `pass_move()`. Exchanges stay out. `EXACT_ENDGAME_TILE_THRESHOLD` stays 6. Witness: scores 10–5, five scoreless turns, racks `AQ` / `S`, `CAT` on the board. Pass settles to spread −5; every play lets `S` go out with `CATS` and the best play spread is −18. Rules oracle: `test_pass_line_beats_every_play_when_the_sixth_zero_is_next`. Detector `test_exact_solver_selects_the_better_pass` passes with no `xfail`. The cutoff-flag question is unresolved and is not this row. A shared `memo` that omitted `root_player` and the lexicon did return a wrong spread; that key is fixed (session 15). |

If a later test fails, add a row here and a regression test. Do not delete the row when it is fixed.
