# Decision log

Supersede a decision by adding a new id that points at the old one. Do not rewrite the old entry.

| ID | Decision | Rejected | Revisit |
| --- | --- | --- | --- |
| D-001 | Python 3.13 standard library for the engine. Details in `STACK_DECISION.md` | Rust, C++, Go, and a mixed stack, for this milestone | Profile shows we cannot reach ~50 replies/s after a Python pass, and a compiler is available |
| D-002 | Development lexicon is ENABLE. CSW24 is not vendored | Downloading or scraping Collins | A local path the user is allowed to use. Results must name the file |
| D-003 | First generator is an anchor-limited trie, checked against an independent enumerator | GADDAG or a minimized DAWG before the tests existed | Simulations need more than ~10 replies/s and a profile says the walk is the cost |
| D-004 | Default going-out rule is WESPA §5.1.4(a)(i), double the rack. `transfer` selects (ii). Six zero scores deduct both racks. Exchange requires 7 in the bag | North-American "both players pass twice" and exchange-with-one-tile | A tournament config file if we add a clock |
| D-005 | The engine rejects illegal words. It does not implement a challenge | Allowing phonies to stay if unchallenged, which WESPA permits | A separate challenge mode for human play. Engine-vs-engine stays adjudicated |
| D-006 | No clock and no overtime penalty in 0.1.0 | A fake clock that nothing reads | When matches are timed against another engine |
| D-007 | Heuristic constants in `evaluate.py` stay frozen after HY-001 | Editing them to fit the 30 games | A new preregistered sample, or a model trained on other games and tested on a locked set |
| D-008 | Profile-driven Python opts: O(1) board count, trie cross masks, skip generator connection re-check, cached lexicon | GADDAG rewrite or Rust port before measuring | Still below 50 opp reply gens/s; revisit compiled generator or simulation caching |
| D-009 | LRU `BoardGenContext` (anchors + cross masks keyed by board fingerprint + lexicon); per-search cache clear; stats on `SearchAgent` | Full `(board,rack)` play-list cache (0% hits on seed 0) | EX-006 shows no material speedup; keep for instrumentation only unless profiling shifts |
| D-010 | Opponent reply evaluation uses `generate_plays_max_score` (exact max score, count only) | Materializing full reply lists for `max(score)` | Root/candidate ranking still needs full `generate_plays`; changing search objective requires new experiment |
| D-011 | EX-008 native max-score path is **opt-in** via `SCRABBLE_NATIVE=1` + installed `scrabble_native` wheel | Default-on native before full-search benchmark | EX-010 shows sustained crowded gain but wheel is not bundled in default install; or parity regression |
| D-012 | EX-012: default SearchAgent reply stays **max_score** | Adopting `max_equity` after inconclusive +10.15 paired spread | New preregistered experiment on full rollout equity or deeper search |
| D-013 | EX-013: default SearchAgent rollout stays **legacy** (`score − reply + leave` on max_score path) | Adopting `equity_minus_reply_score` after inconclusive +2.13 paired spread and 18/40 wins | Preregistered follow-up with deeper search, more trials, or combined objective only if hypothesis is reframed |
| D-014 | `play_match` keeps a 120-turn safety guard (`TURN_GUARD`). A hit sets `end_reason="turn_limit"`, does not settle racks, and is excluded from win/spread aggregates. `match_eval` records `movegen_backend` and refuses to overwrite `--json-out` unless `--overwrite` | Treating a guard hit as a finished game, or deleting the guard | A measured legal game that exceeds 120 turns |
| D-015 | Do not add alpha-beta bound flags in `solve_exact` until a position inside the six-tile cap returns a root move or `score_diff` that disagrees with full minimax. Do key the table with `root_player` and `Lexicon.cache_token()`. Do key the native trie and the board-context cache with `cache_token()` rather than `id()` or `(name, path)`. | Adding flags with no failing fixture. Leaving `id(lexicon)` as a cache key after B-004. | A recorded root mismatch, or a profile that says the missing flags dominate node count |

Argument worth keeping: the domain notes wanted a GADDAG immediately because Quackle and Macondo use one. The skeptic's point was that an unchecked fast generator is worse than a checked slower one. The enumerator tests passed, and 40 ms is enough to play baseline games, so D-003 stands. It should fall once simulation, not correctness, is the bottleneck.
