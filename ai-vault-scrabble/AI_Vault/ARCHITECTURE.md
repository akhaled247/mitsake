# Architecture

One Python package, `scrabble_engine`. No network calls at runtime.

| Module | Role |
| --- | --- |
| `tiles.py` | English values, 100-tile bag, blank identity |
| `board.py` | 15×15 grid and the standard premium map |
| `lexicon.py` | Word set plus a trie. User path via `load_wordlist` (UTF-8, case fold, duplicates collapse, bad tokens skipped). Cache key is path + size + mtime |
| `rules.py` | Legality and scoring. Premiums apply only to squares covered this turn. Bingo +50 after multipliers |
| `moves.py` | Trie scan from anchors, with perpendicular cross-checks. `generate_plays_max_score` for exact max/count without a reply list (search simulations). Optional `SCRABBLE_NATIVE=1` delegates to Rust |
| `native_bridge.py` | Packs board, rack, cross masks, trie bytes for `scrabble_native` (EX-008). Trie reloads when the `Lexicon` object changes |
| `scrabble_native/` | PyO3 extension: native `max_play_score` hot path |
| `evaluate.py` | Placeholder leave values and the triple-word exposure penalty |
| `game.py` | Bag, racks, turn, WESPA endings, JSON save/load. `PublicView` hides the opponent rack |
| `agents.py` | Random, greedy, heuristic, two-ply search |
| `benchmark.py` | Alternating-start series and the score-rate summary |
| `cli.py` | The commands in the project README |
| `search_stats.py` | `SearchStats` counters for search benchmarks |
| `move_gen_context.py` | Board-static anchors and cross masks reused across racks (LRU) |
| `search_benchmark.py` | Greedy vs search on fixed positions (`python -m scrabble_engine.search_benchmark`) |
| `endgame.py` | Alpha-beta exact solver when the bag is empty and racks are known |
| `web_state.py` | JSON public state for the browser (human player 0 only) |
| `web_server.py` | `ThreadingHTTPServer` on loopback, in-memory sessions, `/api/game/*` |
| `match_eval.py` | Recorded match series (`python -m scrabble_engine.match_eval`). `turn_limit` rows stay in `games_detail` and stay out of the aggregate. Writes refuse an existing `--json-out` unless `--overwrite` |

Static UI in `web/` (vanilla HTML/CSS/JS). Entry: `python -m scrabble_engine.web_server`. See `session_checkpoints/2026-10-10-session8.md`.

A play is a list of new tiles on one row or column. The scorer expands through letters already on the board, checks the main word and every new cross-word, and rejects a gap, a missed center on the opening, or a floating word.

The generator's anchors are empty squares next to a tile, or the center on an empty board. A line with no anchor is skipped. Horizontal and vertical passes both run; a one-tile play that is legal on both axes is stored once. This is the Appel and Jacobson anchor idea as a direct trie walk. It is not a GADDAG (D-003).

Search copies the board, samples a rack from the unseen letter counts, and evaluates an opponent reply. Default: `generate_plays_max_score` (greedy score) and trial value `our score − reply score + leave` (`rollout_utility="legacy"`; exposure omitted on our side). Optional `rollout_utility="equity_minus_reply_score"`: `equity(our) − reply score` on the same max-score reply path (EX-013 flag, not default). Optional `reply_eval="max_equity"`: best opponent play by `equity`, trial value `equity(our) − equity(reply)` (`rollout_utility` ignored). Root candidates are still pre-ranked by `equity`. The real opponent rack is not an argument. `match_eval --search-reply-eval` and `--search-rollout-utility` select reply and rollout models for search sides. When the bag is empty and at most six tiles remain on both racks, `SearchAgent` may call `solve_exact` on a position rebuilt from `PublicView` (opponent rack = unseen multiset). The solver's action set is every legal play, then a pass (B-003, fixed 2026-10-12). Exchanges are not generated. The memoized alpha-beta value can still be a cutoff bound. See `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md` for the pre-fix accounting.

`Game.apply` checks the tile total is 100 and the blank total is 2 after every move. Exchange removes tiles, draws the same number, then returns the old tiles and shuffles. That matches WESPA's "draw before you put the unwanted tiles back" order, so the player cannot redraw the tiles just exchanged.

Not in this design: a clock, a challenge (phonies never hit the board), a neural net, or a GADDAG. `solve_exact` does keep an in-search table of alpha-beta values. That table is not a Zobrist table and it does not store bound flags. See the 2026-10-13 addendum in `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`.
