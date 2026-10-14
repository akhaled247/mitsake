# Project status export — ai-vault-scrabble

Audit time: 2026-10-13, 15:00–15:10 America/Chicago (UTC−5). Read-only except this file. No features, defaults, experiments, or existing files were changed by this audit.

This report is for an external consultant who cannot see the repository. Numbers below were read from the working tree, Git, JSON artifacts, or commands run during the audit. Where a figure exists only in a narrative note, that is stated.

## 1. Executive summary

- Repository: `C:\GitHub\scrabble`, project tree `C:\GitHub\scrabble\ai-vault-scrabble`. Branch `main`, tracking `origin/main`, HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586` ("101326 current progress", 2026-10-13 13:25 −0500). Parent is `dc410ac`. Nothing is staged. A large dirty tree is **not committed**.
- Engine `scrabble-engine` 0.1.0, Python 3.13.14, ENABLE lexicon (`lexicons/enable1.txt`, 168,551 words, public-domain ENABLE). Not CSW24. Not tournament-ready.
- This audit: `python -m pytest` collected **136** tests. With an explicit summary: **135 passed, 1 skipped** in 43.87 s (Python) and **135 passed, 1 skipped** in 49.23 s (`SCRABBLE_NATIVE=1`). Exit code 0 both times. The skip is `test_exchange_and_pass`: "seed 3 rack may lack blank for tiny lexicon test". A green suite is not a proof of complete rules or move-generation parity with another engine.
- `SearchAgent` default remains `reply_eval="max_score"`, `rollout_utility="legacy"`, `exact_endgame=True`, 6 candidates, 4 trials. Optional modes `max_equity`, `equity_minus_reply_score`, and `root_playout_spread` exist and are not the default (D-012, D-013, D-016).
- Against `HeuristicAgent` on ENABLE, 40 games, seed base 20261010, search still loses: 17–0–23, mean spread about **−30.95**. That arm's own 95% interval for mean spread is about **−61.4 to −0.55** (excludes 0 on the negative side). That is a deficit versus this heuristic on this sample, not a result against Quackle, Macondo, or BestBot.
- EX-012, EX-013, and EX-014 are all **inconclusive**. None of their paired 95% intervals excludes 0. EX-014 paired mean is **+0.10**, 95% CI **−0.096 to +0.296**, 1 of 40 games changed. Adoption failed. Default stayed `legacy`.
- The recorded Git revision for EX-014 does **not** contain the treatment. `git grep root_playout_spread` at `5365d37` in `agents.py` finds nothing. The dirty `agents.py` SHA-256 is `419fd8ff430cb7b282385f3aa963da8a165aa7df703a55b9babcd6b120604fa5`, which matches the hash written in the results note. Reproduce from the dirty tree plus that hash, not from HEAD alone.
- Exact endgame (`solve_exact`) is implemented for an empty bag and at most 6 tiles on both racks, with a voluntary pass and no exchanges. The transposition table still stores a cutoff value with **no bound flag**. Session 15 found no root mismatch against full minimax on the positions it searched, including a cutoff of 19 against a true value of 5. D-015 leaves flags unimplemented. This is **unresolved**, not fixed.
- Opponent replies that themselves go out are still scored as an immediate score (or equity), not as a settled spread. EX-014 explicitly excluded that correction.
- HY-016 (deeper simulation) is **proposed only**. No preregistration, no code, no profile of the three positions the vault now requires. Macondo, Quackle, and the BestBot announcement were reviewed from public pages and selected source files. No competitor code, lexicon, or leave table was copied. No external-engine match exists.
- Most valuable next action: profile one `SearchAgent.choose` on an opening, a crowded midgame, and an empty-bag position with more than 6 rack tiles, in Python and with `SCRABBLE_NATIVE=1`, then preregister HY-016 only if that profile shows a feasible budget. Do not implement the deeper rollout in that pass. Do not change the default rollout.

## 2. Repository identity and integrity

### Identity

| Item | Observed value |
| --- | --- |
| Workspace | `C:\GitHub\scrabble` |
| Project | `C:\GitHub\scrabble\ai-vault-scrabble` |
| Branch | `main` (`* main 5365d37 [origin/main]`) |
| HEAD | `5365d37c90b3f7c6a443c2c637227797fca8c586` |
| Parent | `dc410acde4bfae295a8e3d25a2773bb8c4a2615b` ("101026 start local scrabble engine and record baselines") |
| History depth | Two commits on this branch. No other local branches were listed. |
| Audit clock | Start 2026-10-13 15:00:45 −05:00. Hash snapshot 15:10:15 −05:00. |
| OS | Windows 11 10.0.26200 (`Windows-11-10.0.26200-SP0`), AMD64 |
| CPU | AMD Ryzen 7 PRO 8840HS, 8 cores, 16 logical processors |
| RAM | 27.67 GB visible; about 9.08 GB free at 15:10 |
| GPU | AMD Radeon 780M Graphics, reported adapter RAM about 4.0 GB. No NVIDIA device was enumerated. No CUDA accelerator is used by the engine. |
| Python | 3.13.14. Executable is the Microsoft Store Python path. |
| Rust | rustc 1.99.0 (`b940084d7` 2026-09-28), cargo 1.99.0 (`5f94df478` 2026-08-27) |
| pytest | 9.1.1 (shown when addopts were overridden) |
| Package | `scrabble-engine` 0.1.0, `requires-python >= 3.11`, maturin build backend |

### Git status

Command: `git status --short --branch` at audit start.

```text
## main...origin/main
 M ai-vault-scrabble/AI_Vault/CURRENT_STATE.md
 M ai-vault-scrabble/AI_Vault/DECISION_LOG.md
 M ai-vault-scrabble/AI_Vault/ENGINEERING_LESSONS.md
 M ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md
 M ai-vault-scrabble/AI_Vault/HYPOTHESES.md
 M ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md
 M ai-vault-scrabble/AI_Vault/NEXT_ACTIONS.md
 M ai-vault-scrabble/AI_Vault/SEARCH_OBJECTIVE_AUDIT_2026-10-12.md
 M ai-vault-scrabble/AI_Vault/SESSION_LOG.md
 M ai-vault-scrabble/AI_Vault/experiments/EX-014_root_playout_spread_preregistration.md
 M ai-vault-scrabble/scrabble_engine/agents.py
 M ai-vault-scrabble/scrabble_engine/match_eval.py
 M ai-vault-scrabble/scrabble_engine/rules.py
 M ai-vault-scrabble/scrabble_engine/search_stats.py
 M ai-vault-scrabble/scrabble_engine/web_server.py
 M ai-vault-scrabble/tests/test_scoring.py
 M ai-vault-scrabble/tests/test_web_api.py
 M ai-vault-scrabble/web/app.js
 M ai-vault-scrabble/web/index.html
 M ai-vault-scrabble/web/styles.css
?? ai-vault-scrabble/AI_Vault/ARCHITECTURE_COMPARISON_2026-10-13.md
?? ai-vault-scrabble/AI_Vault/experiments/EX-014_root_playout_spread_results.md
?? ai-vault-scrabble/AI_Vault/experiments/EX-014_search_vs_heuristic_control_2026-10-13.json
?? ai-vault-scrabble/AI_Vault/experiments/EX-014_search_vs_heuristic_treatment_2026-10-13.json
?? ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-13-session17.md
?? ai-vault-scrabble/scrabble_engine/analysis.py
?? ai-vault-scrabble/tests/test_analysis.py
?? ai-vault-scrabble/tests/test_root_playout_spread.py
?? ai-vault-scrabble/web/analyze.html
?? ai-vault-scrabble/web/analyze.js
?? ai-vault-scrabble/web/landing.js
?? ai-vault-scrabble/web/play.html
```

Staged files: none (`git diff --cached --stat` empty). Unstaged tracked diff at audit start: 20 files, 905 insertions, 181 deletions. Untracked: 12 paths above. **The working tree is not equal to HEAD.** Session 17's checkpoint matches this picture. Session 16's checkpoint still says `master` at `dc410ac`; that was already stale when session 17 started. Git today is authoritative: `main` at `5365d37`.

### Diff by subsystem (tracked, versus HEAD)

| Subsystem | Files | What the diff is |
| --- | --- | --- |
| Search treatment | `agents.py`, `match_eval.py`, `search_stats.py` | Adds opt-in `root_playout_spread`, predicate `_is_root_playout`, counter `root_playout_trials`, CLI choice. Default constructor and `make_agent("search")` still omit the new mode, so they stay `legacy`. |
| Rules | `rules.py` | Empty direction string is treated as "no direction" before inference. Comment says the web UI passes `""` for a one-tile play. |
| Web | `web_server.py`, `web/app.js`, `web/index.html`, `web/styles.css` | Uncommitted UI work already present before session 17, plus later analyze wiring in the server. |
| Tests | `tests/test_scoring.py`, `tests/test_web_api.py` | Direction / preview coverage for the rules change and web flow. |
| Vault | current-state, decisions, hypotheses, registry, limitations, next actions, session log, search-objective audit, EX-014 preregistration | Session 17 conclusions. The preregistration body still opens with "no treatment has been run"; a session-17 addendum contradicts that opening sentence and is the later statement. |

Untracked and therefore also absent from HEAD: position analysis (`analysis.py`, `analyze.html`, `analyze.js`, `test_analysis.py`), landing/play pages (`landing.js`, `play.html`), EX-014 results and both JSON arms, session 17 checkpoint, architecture comparison.

### Source hashes (working tree, 15:10)

Only `agents.py` was hashed at EX-014 match time. That recorded hash matches the file now.

| File | SHA-256 now | In HEAD? |
| --- | --- | --- |
| `scrabble_engine/agents.py` | `419fd8ff430cb7b282385f3aa963da8a165aa7df703a55b9babcd6b120604fa5` | No. Treatment is only in the dirty file. |
| `scrabble_engine/match_eval.py` | `70606c8504327fd89d3c14b01f35eb86ece0c2b14d9e9fbab3a6a9452f169c48` | No. Counter and CLI choice are dirty. |
| `scrabble_engine/rules.py` | `d4284c0ae98ebebbe6a230c1cc7c10be33f346cd12859af99a052e146b336f68` | No. Empty-direction handling is dirty. |
| `scrabble_engine/search_stats.py` | `bb18508dbfea93f55383f3188ea8304c554a47626a693454ba703a047f9005fa` | No. |
| `scrabble_engine/endgame.py` | `d8f8c63375bba22727db0e33ea9f1504e0d0acad470be258fcfab9509083c1d8` | Yes (not in `git status`). |
| `scrabble_engine/game.py` | `df36c77797a11ffb041a760377f91732c2739d09ca6930a9d5349ca9d28d1add` | Yes. |
| `scrabble_engine/moves.py` | `b78b36990e1e018fd6ef24502bbfb5ffa3848ab5acca1ef7bbcf583ba3ec6ab6` | Yes. |

There is no commit, patch file, or `git stash` that isolates the EX-014 treatment. The results note says no engine file was edited between the two arms. This audit did not edit those files before hashing. Files other than `agents.py` were not hashed at match time, so equality of `rules.py` and `match_eval.py` to the match-time bytes is supported by that note, not by a second stored digest.

### Experiments whose recorded revision does not contain the treatment

| Experiment | `git_revision` in JSON | Does that commit contain the treatment? | What can reproduce it |
| --- | --- | --- | --- |
| EX-014 | `5365d37c90b3f7c6a443c2c637227797fca8c586` | No. `root_playout_spread` is absent from `agents.py` at that commit. | Dirty tree. `agents.py` digest above. Both JSON files. Preregistration plus session-17 addendum. No full-tree snapshot. |
| EX-011, EX-012, EX-013 | `dc410acde4bfae295a8e3d25a2773bb8c4a2615b` | The commit message is the initial engine. Session notes say those matches ran on a **dirty** tree that later commits did not fully capture until `5365d37`. No source digest was stored. | JSON game rows can be re-read. Re-running the old treatment from HEAD alone is not guaranteed. EX-014's fresh control matched all 40 EX-013 control spreads, which is evidence the shared `legacy` path still behaves like that arm, not a proof that every dirty file matched. |

### Native activation

`SCRABBLE_NATIVE=1` is read in `moves.generate_plays_max_score`. If set, that function calls `native_bridge.native_max_play_score`. Otherwise it uses the Python max-score walker. Root `generate_plays` is always Python. `max_equity` replies call `generate_plays`, so they stay on Python even when the variable is set.

This audit imported `scrabble_native` successfully from the user site-packages wheel (`scrabble_native\__init__.py` under the Python 3.13 local packages). `SCRABBLE_NATIVE` was unset before the import check and was unset after the native pytest. The wheel is not part of a default source checkout; it must already be installed. Build path recorded in EX-008: `python -m maturin build --release` from `scrabble_native` (PyO3 0.22.6) and `pip install` of the wheel. This audit did not rebuild.

### Lexicon

`default_lexicon_path()` returns `ai-vault-scrabble/lexicons/enable1.txt`. `load_wordlist` keeps lines that are alphabetic and length 2–15. Count measured this audit: **168,551**, name `enable1`.

Provenance (`lexicons/ENABLE_ATTRIBUTION.txt` and `AI_Vault/LICENSING_AND_DATA.md`): ENABLE, public domain, Alan Beale and M. Cooper. Downloaded 2026-10-10 from `https://raw.githubusercontent.com/dolph/dictionary/master/enable1.txt`. It is a development list. WESPA Rules V5.1 Appendix 2 names Collins Official SCRABBLE Words, 5th edition (2019). That PDF does not name CSW24. CSW24 is not in the repo. The project source has **no chosen license**. Do not call the project open source. Do not call ENABLE results CSW24 results.

## 3. Implementation inventory

Status words used below: **implemented and tested**, **implemented, partially tested**, **implemented, known limitation**, **planned, not implemented**, **unknown**.

### Core game engine

Board: `board.py` `Board`, 15×15, premium map, lazy fingerprint, tile count. **Implemented and tested** (`test_tiles_board.py`, scoring tests).

Bag and rack: `tiles.py` `make_bag`, `DISTRIBUTION`, 100 tiles, 2 blanks, face values. Rack size 7. **Implemented and tested** (`test_tiles_board.py`, `test_game.py` tile invariant).

Legal moves: `rules.score_placements` checks bounds, gaps, connection, lexicon membership, blanks. `Game._play` scores before taking tiles. Rejected plays leave state unchanged (`test_rejected_play_leaves_state_unchanged`). **Implemented and tested** for the loaded lexicon. Not checked by diffing a full board against Quackle.

Scoring: premiums apply only to newly covered squares. Blank face value 0; word premium still applies. Bingo `BINGO_BONUS = 50` after word totals (`rules.py`). **Implemented and tested** with hand fixtures in `test_scoring.py`.

Blanks: designated letter on the board, token lowercase. Move generation compared to a window enumerator and hand scores (`test_blank_movegen.py`). **Implemented, partially tested** (not a full-board external diff).

Exchange: `EXCHANGE_MIN_BAG = 7`. `Game._exchange` draws replacements before returning tiles to the bag, then shuffles. Pass is a zero-score turn. **Implemented and tested** (`test_exchange_draws_before_returning`). A dedicated partial-draw-when-bag-short test was marked unverified in the 2026-10-11 rules audit.

Bingo: inside `score_placements` when seven tiles are played. **Implemented and tested**.

Termination: empty rack after a play calls `_settle_playout`. Six consecutive zero scores call `_settle_six_zeros` (both racks deducted). `play_match` stops at `TURN_GUARD = 120` with `end_reason="turn_limit"` and **does not** settle racks (D-014). Match aggregates omit truncated games. **Implemented and tested** for playout and six zeros. The 120-turn stop is a safety guard, not a WESPA rule.

Settlement modes: `wespa_double` adds `2 * opponent face value` to the player who went out. `transfer` adds that face value to the winner and subtracts it from the opponent. Score difference changes by `2V` in both modes (`game.py` `_settle_playout`). Default is `wespa_double`. **Implemented and tested**.

Save/load: `Game.to_dict`, `from_dict`, `save`, `load`, including RNG state. **Implemented and tested** (round-trip in `test_game.py`).

### Lexicon and move generation

Loader: `lexicon.load_wordlist`, UTF-8, length filter. Missing file and non-UTF-8 raise `ValueError` (session 12). Cache key is resolved path plus size and mtime (`get_cached_lexicon`). **Implemented and tested** (`test_lexicon_loader.py`).

Trie: `TrieNode` with edge map, `cross_letter_mask`, `serialize_trie_for_native`. **Implemented and tested**.

Generator: anchor-limited trie walk in `moves._scan_line` / `generate_plays`. Not a GADDAG (D-003). Cross masks from `move_gen_context.BoardGenContext`, keyed by board fingerprint and `Lexicon.cache_token()` (B-004). Cache cleared at the start of `SearchAgent.choose`. **Implemented and tested** against an independent enumerator on small racks and hooks (`test_moves.py`). **Known limitation:** no full-board equality test against another engine.

Blanks in generation: **implemented, partially tested** (`test_blank_movegen.py`).

Native parity: `generate_plays_max_score` only. Python and native summaries matched on opening, crowded, empty board, and 100×3 property racks in EX-008, and on the blank fixtures. **Implemented and tested** on those fixtures. Root play lists are not generated in Rust.

Identity rules: do not key caches by `id(lexicon)` or `(name, path)`. Use `cache_token()`. **Implemented and tested** after B-002 and B-004. The EX-008 results writeup still describes the old `(name, path)` key. Current `native_bridge.py` is authoritative.

### Agents and search

| Agent | Class | Behavior | Status |
| --- | --- | --- | --- |
| Random, play-biased | `RandomAgent(mode="plays")` | Uniform among plays | Implemented and tested at unit level. This was the HY-002 opponent. |
| Random, uniform | `RandomAgent(mode="uniform")` | Includes pass/exchange in the draw | Implemented, unit-level. Not the HY-002 opponent. |
| Greedy | `GreedyAgent` | Maximum immediate score | Implemented and tested. |
| Heuristic | `HeuristicAgent` | `equity` = score + leave − exposure | Implemented. Leave table is a frozen placeholder (D-007). |
| Search | `SearchAgent` | See below | Implemented, known limitation on strength and on utility. |

`SearchAgent.choose` (`agents.py`):

1. If `exact_endgame` and the bag is empty and combined rack tiles ≤ 6, rebuild a `Game` from the public view and return `solve_exact`. On failure it falls through.
2. Otherwise `generate_plays`, rank by `(equity, score, tie_key)`, keep `candidates` (default 6).
3. For each candidate, `trials` (default 4) samples of `opponent_rack_size` tiles from the unseen multiset. The true opponent rack is not an input while the bag is nonempty. When the bag is empty, unseen is the opponent rack.
4. Trial value depends on flags. Defaults: `reply_eval="max_score"`, `rollout_utility="legacy"` → `move.score − max_reply_score + leave`. Exposure is not in that expression.
5. `equity_minus_reply_score`: `equity(our) − reply_score`.
6. `root_playout_spread`: only if the play empties the mover rack, `bag_count == 0`, unseen count equals opponent rack size, and the sample length equals that size. Then `move.score + 2 * sum(tile.value)`. No reply generation. Every other trial stays on legacy.
7. `max_equity` ignores `rollout_utility` and uses `equity(our) − equity(reply)` via full `generate_plays`.

`make_agent("search")` sets exact endgame and `max_score` and does not pass `rollout_utility`, so the default remains `legacy`.

Hidden-information: sampling uses `PublicView.unseen` only. Exact endgame from a public view requires the bag to be empty so unseen is the opponent rack (`game_from_public_view` raises otherwise).

No rack inference (HY-003, not implemented). No second ply of our own future draw. No win-probability model.

### Exact endgame solver

`endgame.py`. Eligible when the game is unfinished, the bag is empty, and both racks together have ≤ `EXACT_ENDGAME_TILE_THRESHOLD` (6).

Algorithm: alpha-beta over `generate_plays` plus `pass_move()`. No exchanges. Each child is `Game.apply` on a clone, so settlement uses the real rules. Utility is root player's score minus opponent's. Root returns the best move and `score_diff`.

Transposition table: `_state_key` includes lexicon `cache_token()`, `root_player`, board tokens, both racks, side to move, scores, consecutive zeros, over, end reason. `endgame_mode` is omitted because both modes change the spread by the same `2V`. On a cutoff, `alphabeta` stores `best` with **no bound flag** and later returns that stored number as if it were exact. **Implemented, known limitation.** Evidence so far is in section 4. D-015: do not add flags until a root move or `score_diff` disagrees with full minimax.

Independent oracle: `tests/test_endgame_oracle.py`. Session 15 reports a match on the hook, the pass witness, the loose-cutoff position, and 787 + 292 random empty-bag positions. This audit did not re-count those positions; the test file still exists and the full suite passed.

### Native backend

Rust modules: `scrabble_native/src/{lib,movegen,score,board,trie}.rs`. Python bridge: `native_bridge.py`. Entry points: `init_trie`, `max_play_score`. Global trie mutex. Cross masks are still computed in Python and passed in.

Tested path: max immediate score and play count. Unsupported: full `generate_plays`, equity replies, root candidate lists, exact solver.

Python/native equivalence: fixture parity passed under `SCRABBLE_NATIVE=1` this audit (135 passed, 1 skipped, and the native importorskip tests ran because the module imports). That is not a proof for every board.

### Match evaluation

`python -m scrabble_engine.match_eval`. `play_series_recorded` alternates the starting seat (`agent_a_starts` when the index is even), seeds player 0 with `base+index` and player 1 with that plus 10000, and records lexicon, endgame, candidates, trials, reply mode, rollout mode, `movegen_backend` from the environment variable, truncation, and `root_playout_trials`. `summarize` in `benchmark.py` uses an n−1 standard error and a normal 95% interval `mean ± 1.96·SE`. Intervals are null when `n < 2`. Existing `--json-out` is refused unless `--overwrite` (D-014). **Implemented and tested** (`test_match_integrity.py`, `test_benchmark.py`).

`movegen_backend` records whether the environment variable was set. It does not trace which calls actually entered Rust.

CLI also has `python -m scrabble_engine` for new/play/analyze/self-play (`cli.py`). Search benchmark: `python -m scrabble_engine.search_benchmark`.

### UI and API

Start: `python -m scrabble_engine.web_server` binds `127.0.0.1:8765` by default.

Routes observed in `web_server.py`:

- `GET /api/health`, `GET /api/board`, `GET /api/game/{id}`
- `POST /api/game/new`, `POST /api/analyze`
- `POST /api/game/{id}/{preview,play,exchange,pass,ai-turn,reset}`
- Static files under `web/`, including `/`, and any file that stays inside the web root (`play.html`, `analyze.html` if present).

`public_state` exposes the human rack, not the opponent rack or bag order. Sessions are in memory. No authentication. AI moves are client-triggered. Analysis endpoint accepts a board, rack, and optional opponent rack text; that is an explicit user-supplied position, not a hidden-rack leak from a live game.

Tests: `test_web_api.py` (12 tests, one conditional skip). **Implemented, partially tested.** Session notes say interactive browser QA was not done in early sessions. This audit did not click through the browser. A prior terminal session still listed `python -m scrabble_engine.web_server --port 8765 --quiet` as running (started 2026-10-13 19:18 UTC). This audit did not stop or restart it, and did not confirm which code that process imported.

## 4. Testing and correctness status

### Commands this audit ran

Working directory: `C:\GitHub\scrabble\ai-vault-scrabble`. `pyproject.toml` sets `addopts = "-q"`, which hid the "N passed" line until addopts were overridden. `-p no:cacheprovider` was used on the summary runs. Experiment JSON files were not passed to any writer.

| Command | Exit | Result |
| --- | --- | --- |
| `python -m pytest --collect-only -o addopts=` | 0 | **136 tests collected** in 0.30 s |
| `python -m pytest -q --tb=line` (default addopts) | 0 | Progress reached 100% with one `s`. Summary line absent in that capture. |
| `python -m pytest -o addopts= -q --tb=no -p no:cacheprovider` | 0 | **135 passed, 1 skipped in 43.87s** |
| `$env:SCRABBLE_NATIVE='1'; python -m pytest -q --tb=line` | 0 | Same progress shape, one `s`. Summary line absent in that capture. |
| `$env:SCRABBLE_NATIVE='1'; python -m pytest -o addopts= -q --tb=no -p no:cacheprovider` | 0 | **135 passed, 1 skipped in 49.23s** |
| `python -m pytest -o addopts= -rs tests/test_web_api.py::test_exchange_and_pass` | 0 | SKIPPED: seed 3 rack may lack blank for tiny lexicon test |

`SCRABBLE_NATIVE` was removed after the native run. Native import succeeded, so `pytest.importorskip("scrabble_native")` tests were collected and, given a single skip overall, they were not the skip.

### Coverage map

| Area | Evidence | Status |
| --- | --- | --- |
| Core rules, premiums, bingo, blanks as scores | `test_scoring.py`, rules audit 2026-10-11 | Tested on hand fixtures |
| Move generation completeness | Enumerator on small racks and hooks | Partial |
| Blanks in the generator | `test_blank_movegen.py` plus native max-score on those fixtures | Partial |
| Tile conservation | `assert_tile_invariant`, `test_game.py` | Tested |
| Save/load | `test_game.py` | Tested |
| Public-view boundary | `test_game.py`, `test_web_api.py` opponent-rack privacy | Tested for the serializer |
| Native parity | `test_native_max_score.py` and full suite under the env flag | Fixture-level |
| Exact solver | `test_endgame.py`, `test_search_endgame.py` | Tested inside the 6-tile cap |
| Independent minimax | `test_endgame_oracle.py` | Tested on the oracle's fixtures; not a universal proof |
| Cache isolation | B-004 regression `test_cross_masks_follow_each_memory_lexicon`; native trie follows `cache_token()` | Tested for the known bug |
| Match runner | `test_match_integrity.py` | Tested for truncation exclusion and overwrite refusal |
| API | `test_web_api.py` | Tested. Browser not re-checked this audit. |
| Search utility | `test_search_reply_eval.py`, `test_search_rollout_utility.py`, `test_search_objective_audit.py`, `test_root_playout_spread.py` (15 tests) | Tested for the coded formulas |
| Endgame settlement | `test_game.py` plus EX-014 tests for both modes on the utility oracle | Tested. Match experiments use `wespa_double` only. |

### Unresolved and skipped

- No open row in `BUG_LEDGER.md`. B-001, B-002, B-003, B-004 are marked fixed.
- Transposition-table bounds: unresolved. See below.
- Reply-side going-out utility: known omission, not filed as a bug. EX-014 forbade folding it into that experiment.
- One skipped test, conditional on the seed-3 rack. Not an expected failure (`xfail` count this run: none observed; the old B-003 xfail was removed in session 14).
- Untested relative to a tournament: challenge, clock, overtime, resignation, CSW24 word validity, full-board move list versus Quackle or Macondo.
- `uniform` random was not the strength opponent in HY-002.

### Transposition-table cutoff

Code today (`endgame.py` `alphabeta`): after a beta cutoff the function writes `table[key] = best` and returns it. A later lookup returns that value with no test against alpha or beta. A cutoff at a minimizing node is an upper bound. Reusing it as an exact score can, in principle, change a root decision.

Evidence, from `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md` (addendum 2026-10-13) and `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`, not re-executed as a new search this audit:

- An independent full minimax that does not prune and does not read the table matched `solve_exact` on the hook, the pass witness, a loose-cutoff position, and 787 + 292 random empty-bag positions inside the tile cap.
- Loose-cutoff fixture (center `A`, racks `IB` / `OC`, scores 20–5, small lexicon in `test_endgame_oracle.py`): after a better root move raises alpha to 32, the minimizer cuts off. The stored number on that line is 19. The true value of the inferior reply is 5. The root still selects `BI` at 32, matching full minimax.
- One of the 787 positions reused a non-exact upper bound, and that reuse still had `cached <= alpha`. No unsafe reuse (upper bound with `cached > alpha`, or lower bound with `cached < beta`) was reported.
- D-015 therefore did not add bound flags.

This is evidence against a root error **on the searched set**. It is not a proof for every position inside the cap. The bug shape is still in the source. Do not describe it as resolved.

## 5. Complete experiment ledger

No experiment used Quackle, Macondo, BestBot, or CSW24. Lexicon for match artifacts is ENABLE, 168,551 words, unless noted. Endgame mode on the JSON match files is `wespa_double`. Score-rate counts a draw as 0.5. Paired intervals below were recomputed this audit from `games_detail` as mean ± 1.96·SE with the n−1 variance, except where the artifact has no per-game rows.

Primary strength fact, repeated so it is not confused with a win: a positive paired point estimate whose interval contains 0 did **not** meet any of these experiments' adoption rules.

### Summary

| ID | Hypothesis | n | Primary result | Decision |
| --- | --- | --- | --- | --- |
| EX-000 | Timing only | 1 | 2.42 s, 23 turns | Not a result |
| EX-001 / HY-001 | Heuristic vs greedy | 30 | Score-rate 0.55, CI 0.372–0.728; spread −3.67 | Inconclusive |
| EX-002 / HY-002 | Greedy vs play-biased random | 20 | 20–0–0, spread +402.95 | Supported for that claim only |
| EX-003 | Search smoke | 1 position | 1.938 s, `H8 PIBAL 20` | Not a match |
| EX-004 | Profile opening | 5×4 | Choose 1.40 s after opts; 14.3 replies/s | Profiling |
| EX-005 | Benchmark smoke | 2 positions | Same opening word, different square | Not strength |
| EX-006 | Board-context cache | 2 positions | 15/21 hits; no ≥5% wall gain | Kept for instrumentation |
| EX-007 | Max-score replies | 2 positions | Crowded wall −29%; same moves | Adopted as the max-score path (D-010) |
| EX-008 | Native max-score | Microbench | Parity pass; ~22× per call | Opt-in only (D-011) |
| EX-009 | Trie edges + rack array | 2 positions | Crowded 3.77→3.44 s; same moves | Kept |
| EX-010 | Native inside search | 2 positions | Crowded ~15×; opening ~9.5× after warmup | Opt-in confirmed |
| EX-011 / HY-012 | Exact endgame in search | 20 vs greedy | Score-rate +0.025 | Inconclusive |
| EX-012 / HY-013 | Equity reply | 40 vs heuristic | Paired spread +10.15, CI includes 0 | Inconclusive |
| EX-013 / HY-014 | Equity rollout | 40 vs heuristic | Paired spread +2.125, CI includes 0 | Inconclusive |
| EX-014 / HY-015 | Root playout spread | 40 vs heuristic | Paired spread +0.10, CI includes 0 | Inconclusive |
| HY-003 | Rack inference | — | Not implemented | Open |
| HY-004 | Broader exact endgame | — | Threshold 6 only | Partial |
| HY-005 | Top-k generation | — | Preregistered, deferred | Unrun |
| HY-016 | Deeper simulation | — | Not preregistered | Proposed |

### EX-001 / HY-001

| Field | Value |
| --- | --- |
| Question | Does `HeuristicAgent` have score-rate above 0.5 against `GreedyAgent`? |
| Control | `GreedyAgent` (maximum immediate score) |
| Treatment | `HeuristicAgent` (`equity`) |
| Dataset | ENABLE, `wespa_double`, 30 games |
| Design | Seed 20261010, A starts on even indexes. JSON `candidates`/`trials` fields are 4 and 3; those fields do not change greedy or heuristic. |
| Gates | Engine tests of that day (session log: 33 passed after the one-game interval fix). Not re-run as a named gate in the JSON. |
| Performance | `elapsed_s` 69.371. Backend not recorded. |
| Outcome | 16–1–13. Score-rate 0.55 (SE 0.0908, 95% CI 0.372–0.728). Mean spread −3.667 (SE 18.58, CI −40.1 to +32.8). |
| Uncertainty | Score-rate interval contains 0.5. Spread interval contains 0 and the point estimate favors greedy. |
| Decision | Inconclusive. Do not retune `TILE_LEAVE` on these 30 games (D-007). |
| Evidence | `AI_Vault/experiments/HY-001.json`. No `git_revision` field. |
| Limitation | ENABLE only. Placeholder leave values. Spread and win rate disagree in sign. |

### EX-002 / HY-002

| Field | Value |
| --- | --- |
| Question | Does maximum score beat play-biased random legal plays? |
| Control | `RandomAgent` mode `plays` (`agent_b=random`) |
| Treatment | `GreedyAgent` |
| Dataset | ENABLE, `wespa_double`, 20 games, seed 20261011 |
| Design | Alternate start |
| Gates | Same early suite. Not a tournament test. |
| Performance | `elapsed_s` 33.863 |
| Outcome | 20–0–0. Mean spread +402.95 (SE 20.63, CI +362.5 to +443.4). Score-rate SE 0, so the normal interval collapses to [1, 1]. Wilson interval cited in the hypothesis file is about 0.84–1.00. |
| Uncertainty | The sweep is clear against this opponent. The preregistered normal interval was degenerate. |
| Decision | Supported for "score maximization beats uniform legal plays" on this lexicon. Not a strength claim against a heuristic or an external engine. |
| Evidence | `HY-002.json` |
| Limitation | Opponent is weak by construction. `uniform` mode was not used. |

### EX-003 through EX-005

EX-003: one opening, seed 7, 5 candidates × 4 trials, 1.938 s, choice `H8 PIBAL 20` (`search_probe.json`). Not a match.

EX-004: cProfile of `analyze` on `sample_opening.json`. After D-008, agent-only choose about 1.395 s and 14.3 reply generations/s. Hotspot was `generate_plays` / trie walk, not leave or sampling (`profile_analyze_opening_interpretation.md`).

EX-005: two-position suite, seed 0, 5×4. Opening search `H8 PIBAL 20` versus greedy `8D PIBAL 24`. Crowded search `7G FACT 27` versus greedy `E5 ANCIENT 36`. Same main word on the opening only. Not a match (`search_benchmark_suite.json`).

### EX-006

| Field | Value |
| --- | --- |
| Question | Does an LRU board-generation context (anchors and cross masks) reduce search wall time? |
| Control / treatment | Same two positions before and after the cache |
| Dataset | ENABLE, seed 0, 5×4 |
| Design | Opening plus one greedy ply. Not a match. |
| Gates | Session log: 42 tests at the time |
| Performance | Context hits 15/21. Opening search wall stayed about 1.64 s. Crowded search went from about 5.78 s to 6.43 s on the single after-run (no gain). |
| Outcome | No material speedup. Moves unchanged (`H8 PIBAL 20`, `7G FACT 27`). |
| Decision | D-009: keep for instrumentation. Do not add another cache before a new profile. |
| Evidence | `EX-006_board_gen_context_cache.md`, `search_benchmark_suite_session3_*_2026-10-10.json` |
| Limitation | Single runs. A rack play-list cache was tried and had 0/20 hits on seed 0; it was not adopted. |

### EX-007

| Field | Value |
| --- | --- |
| Question | Can opponent max score be computed without materializing the reply list? |
| Control | Session-4 baseline suite |
| Treatment | `generate_plays_max_score` |
| Dataset | Same two positions, ENABLE, seed 0, 5×4 |
| Performance | Crowded search wall 5.040 s → 3.576 s (about −29%). Reply rate 3.97 → 5.59 /s. Opening 1.528 → 1.320 s. |
| Outcome | Same moves and the same reply totals (opening 17,225 legal replies summed; crowded 58,700, max 19,036). |
| Decision | Adopted for the max-score reply path (D-010). Root ranking still uses full `generate_plays`. |
| Evidence | `EX-007_incremental_max_reply_score.md`, session-4 JSON files, crowded profile |
| Limitation | Python only. Later native work changes the absolute times. |

### EX-008

| Field | Value |
| --- | --- |
| Question | Does a Rust max-score generator match Python and beat it by ≥1.5×? |
| Control | Python `generate_plays_max_score` |
| Treatment | `SCRABBLE_NATIVE=1` |
| Dataset | ENABLE. Fixtures: opening, crowded, empty board. Property: 100 racks × 3 boards, seed 808. |
| Gates | pytest 49 passed with and without the flag (historical). Parity of max score and count versus full `generate_plays`. |
| Performance | Crowded microbench, 20 calls × 5 outer means, 354 legal plays: Python 29.97 ms/call, native 1.34 ms/call, about 22.4× including packing and PyO3. Gate passed. |
| Decision | Opt-in only (D-011). Not the default install. |
| Evidence | `EX-008_native_movegen_results.md`. No JSON of the microbench was found; the table is in that markdown. |
| Limitation | The results note still says the trie reloads on `(name, path)`. That key was later wrong (B-002, B-004). Current code uses `cache_token()`. Historical speed numbers are not a description of today's cache key. |

### EX-009

Trie edge map and a length-27 rack array. Crowded search 3.768 s → 3.442 s, same `7G FACT 27`, reply total 58,700. Opening 1.390 → 1.118 s, same `H8 PIBAL 20`. Evidence: session-5 JSON files and `EX-009_trie_walk_hotpath.md`. Adopted as an internal Python change. Not a strength experiment.

### EX-010

| Field | Value |
| --- | --- |
| Question | Does native max-score change full `SearchAgent` results or only speed? |
| Control | Python suite, session 7 |
| Treatment | `SCRABBLE_NATIVE=1` |
| Dataset | ENABLE, seed 0, 5×4, two positions |
| Gates | Historical pytest 49/49 both modes |
| Performance | Single JSON runs: crowded search 4.183 s (4.78 replies/s) vs native 0.223 s (89.9/s). Opening single run: Python 1.184 s vs native 1.301 s (native slower once, attributed to cold trie init). |
| Repeated runs | Written in the markdown, **not** in the JSON: crowded Python 3.51 ± 0.13 s vs native 0.23 ± 0.01 s (~15.4×, ~88 replies/s). Opening after warmup: Python 1.19 s vs native 0.13 s (~9.5×, ~160 replies/s). |
| Outcome | Same moves: `H8 PIBAL 20` and `7G FACT 27`. Same reply totals. |
| Decision | Keep native opt-in (D-011). |
| Evidence | `EX-010_native_full_search_validation.md`, `search_benchmark_suite_session7_*_2026-10-10.json` |
| Limitation | The opening 9.5× figure has no saved per-run JSON. Root generation stays Python. `git_revision` not in the benchmark JSON. |

### EX-011 / HY-012

| Field | Value |
| --- | --- |
| Question | Does exact endgame (empty bag, ≤6 tiles) raise search-vs-greedy score-rate by ≥0.10? |
| Control | `search_exact_endgame=false` |
| Treatment | `search_exact_endgame=true` |
| Dataset | ENABLE, `wespa_double`, search vs greedy, 6×4 |
| Design | 20 games, seed 20261010, alternate start. All 20 detail rows `end_reason=playout`. |
| Gates | Session 9 tests: 62 passed, 1 skipped (historical). |
| Performance | Control wall 662.8 s. After wall 804.31 s. Backend field absent. These walls are much slower than later native matches. |
| Outcome | Control 10–2–8, score-rate 0.55 (CI 0.338–0.762), mean spread −2.45 (CI −40.3 to +35.4). After 11–1–8, score-rate 0.575 (CI 0.358–0.792), mean spread −0.30 (CI −38.0 to +37.4). |
| Uncertainty | Recomputed paired mean of (after − control) spread: **+2.15**, SE 1.02, 95% CI **+0.16 to +4.14**, 7 games changed. That interval excludes 0, but the **preregistered bar was score-rate +0.10**, and 0.025 is below it. Do not retcon the spread interval into an adoption. |
| Decision | Inconclusive. Exact endgame stayed on because it is a correctness feature of empty-bag play, not because HY-012 cleared its bar. |
| Evidence | `EX-011_search_vs_greedy_{control,after}_2026-10-10.json`, both `git_revision=dc410ac`. Results markdown. |
| Limitation | Slim `EX-011_search_vs_greedy_before_2026-10-10.json` records 10–2–8, spread −2.5, wall 69.6 s, and has no `games_detail`. It is a different, faster note of the pre-change baseline, not the paired control file. Session 9 also states search vs heuristic 9–0–11, spread −18.6, and heuristic vs greedy 13–1–6, spread +17.8, with no JSON files found for those two rows. |

### EX-012 / HY-013

| Field | Value |
| --- | --- |
| Question | Does `max_equity` reply plus `equity − equity(reply)` beat `max_score` by ≥0.08 score-rate and ≥12 paired spread, with ≥22 wins, over 40 games vs heuristic? |
| Control | `search_reply_eval=max_score`, exact endgame on |
| Treatment | `search_reply_eval=max_equity` |
| Dataset | ENABLE, `wespa_double`, 6×4, seed 20261010 |
| Design | 40 pairs, A starts on even indexes, all `playout` |
| Gates | Historical: 65 passed, 1 skipped, both backends |
| Performance | Control 1613.5 s (~40.3 s/game). Treatment 1496.6 s. Consistent with Python, not the later ~4.4 s native games. `movegen_backend` absent. |
| Outcome | Control 17–0–23, score-rate 0.425 (CI 0.270–0.580), mean spread −30.95 (CI −61.35 to −0.55). Treatment 18–0–22, score-rate 0.450 (CI 0.294–0.606), mean spread −20.80 (CI −54.03 to +12.43). |
| Uncertainty | Recomputed paired mean **+10.15**, SE 17.42, 95% CI **−23.99 to +44.29**, 37 of 40 games changed. Interval includes 0. Win bar 22 not met. Spread bar +12 not met. |
| Decision | Inconclusive. Default stays `max_score` (D-012). |
| Evidence | `EX-012_search_vs_heuristic_{control,treatment}_2026-10-10.json`, `git_revision=dc410ac`, dirty-tree caveat. |
| Limitation | Wide SE. No Python-vs-native label. Secondary match vs greedy was not run. |

### EX-013 / HY-014

| Field | Value |
| --- | --- |
| Question | With `max_score` replies unchanged, does `equity − reply_score` raise paired spread by ≥12 and wins to ≥22 versus heuristic? |
| Control | `search_rollout_utility=legacy` |
| Treatment | `equity_minus_reply_score` |
| Dataset | ENABLE, 40 games, seed 20261010, 6×4, exact endgame on, `max_score` |
| Design | Same pairing as EX-012. All 40 `playout`. |
| Gates | Session 12 close: historical 72 passed, 1 skipped. |
| Performance | Fast control 191.095 s (4.78 s/game). Treatment 193.918 s (4.85 s/game). Python control replication 1381.522 s. The fast files have **no** `movegen_backend`. The speed matches later native EX-014; the field itself does not prove the flag. |
| Outcome | Control 17–0–23, mean spread −30.95. Treatment 18–0–22, mean spread −28.825. |
| Uncertainty | Recomputed paired mean **+2.125**, SE 3.788, 95% CI **−5.30 to +9.55**, 3 games changed. Interval includes 0. |
| Decision | Inconclusive. Default stays `legacy` (D-013). |
| Evidence | Three JSON files dated 2026-10-11. `git_revision=dc410ac`. |
| Limitation | Python control spreads match the fast control on all 40 rows (rechecked this audit: 0 mismatches). There is no Python treatment file. A treatment process without native was aborted (terminal history) and did not leave `EX-013_search_vs_heuristic_treatment_python_2026-10-11.json`. |

### EX-014 / HY-015

Full audit is section 6. Ledger row: inconclusive, paired mean +0.10, 95% CI −0.096 to +0.296, default unchanged (D-016).

### Unrun or open

- HY-003 rack inference: not implemented. Blocked on speed in the hypothesis note.
- HY-004: only the 6-tile empty-bag solver is wired.
- HY-005 top-k reply preregistration: deferred after EX-006 showed no generation savings (`HY-005_topk_reply_preregistration.md`). No match.
- HY-016: proposed in `HYPOTHESES.md`. No preregistration, no code, no profile.

## 6. EX-014 audit

Preregistration: `AI_Vault/experiments/EX-014_root_playout_spread_preregistration.md` (session 16 text plus a session-17 addendum). Results: `EX-014_root_playout_spread_results.md`. Checkpoint: `session_checkpoints/2026-10-13-session17.md`. Code: dirty `agents.py` as hashed above. Tests: `tests/test_root_playout_spread.py`.

### Does the code match the preregistration?

Yes, on the points that decide the experiment.

Predicate `_is_root_playout` requires `kind=="play"`, `bag_count==0`, empty `remaining_letters`, `sum(unseen)==opponent_rack_size`, and `len(sampled)==opponent_rack_size`. Treatment return is `move.score + 2 * sum(tile.value for tile in sampled)` and it returns before `generate_plays_max_score`. Other trials fall through to legacy (`score − reply + leave`). `max_equity` returns earlier and ignores the mode. `make_agent` and the CLI default remain `legacy`. The sample is still drawn before the value call, so skipping the reply does not reshuffle later trials. `solve_exact` is not modified.

The opening paragraphs of the preregistration still say the mode is unimplemented. The addendum dated session 17 says section 5 passed and the match ran. Trust the addendum, the results file, and the source.

### Activation

`root_playout_trials` counts trials, not games and not solver calls. Treatment JSON: sum **40** trials across **4** games.

| Index | Seed | Trials | Control spread | Treatment spread |
| --- | ---: | ---: | ---: | ---: |
| 15 | 20261025 | 24 | 38 | 38 |
| 18 | 20261028 | 4 | 17 | 21 |
| 28 | 20261038 | 4 | 50 | 50 |
| 31 | 20261041 | 8 | 32 | 32 |

At 4 trials per decision, 40 trials means 10 candidate evaluations hit the terminal branch. Three of the four games kept the same spread. Control sum is 0. The match JSON does **not** record how often `solve_exact` ran. The code path still prefers the solver whenever the bag is empty and combined tiles ≤ 6, so those positions never reach this utility. A unit test monkeypatches `_rollout_trial_value` and expects it not to run on the 1+1 fixture while exact endgame is on, and expects it to run on an empty bag with 8 rack tiles.

### Settlement modes and the positive-reply case

The match used only `wespa_double`, which is what section D required. Both modes were required in the correctness tests, not in the 40-game match. `test_player_one_and_both_settlement_modes_match_apply` exists. `test_positive_reply_is_not_subtracted_after_the_game_ends` exists. `test_treatment_does_not_generate_a_reply` exists. This audit's full suite passed, including those 15 tests (they are part of the 136). The results note says the oracle is `Game.apply`'s score difference, not a second copy of `2V`.

### Default

Not changed. `SearchAgent.__init__` default is `rollout_utility="legacy"`. `make_agent("search")` does not override it. D-016 records the decision.

### 40-pair outcome (recomputed this audit)

Both arms: search vs heuristic, 40 games, seed 20261010, ENABLE 168,551, `wespa_double`, 6×4, `max_score`, exact endgame on, `movegen_backend=native`, `max_turns=120`, `truncated_games=0`, every `end_reason=playout`. A starts on all 20 even indexes. Pairing keys match.

| Arm | W–D–L | Mean spread | Spread 95% CI (unpaired, from JSON) | Wall |
| --- | --- | ---: | --- | ---: |
| Control `legacy` | 17–0–23 | −30.95 | −61.35 to −0.55 | 176.381 s |
| Treatment `root_playout_spread` | 17–0–23 | −30.85 | −61.27 to −0.43 | 179.206 s |

Paired Δ = treatment `spread_a` − control `spread_a`:

- n = 40
- mean = **+0.10**
- SE = **0.10** (n−1 divisor)
- 95% interval = **−0.096 to +0.296**
- nonzero deltas = **1** (index 18, seed 20261028, A starts, 17 → 21, Δ = +4)
- wall ratio = 179.206 / 176.381 = **1.016** (cap was 1.15)

The interval includes 0. The mean is far below the +10 adoption bar. Fresh control spreads match all 40 rows of `EX-013_search_vs_heuristic_control_2026-10-11.json`. That file was not the control input; both EX-014 arms were new runs.

### Reproducibility

`git_revision` in both JSON files is `5365d37`, which does not contain `root_playout_spread`. Confirmed with `git grep` during this audit (no match, exit 1). The results note records the `agents.py` SHA-256, and the file on disk still has that digest. There is no commit, no patch, and no hash of `rules.py` or `match_eval.py` from match time. The dirty `rules.py` change (empty direction string) was already present and is unrelated to the rollout formula, but it is part of the tree both arms shared.

### Adoption

Section G first matching rule: the run is valid (40 pairs, same backend, no truncation, tests passed, only the rollout flag differs) and the mean is ≥ 0 while the +10 bar and the interval requirement fail. Outcome: **inconclusive**. Default stays `legacy`. A positive point estimate is not an improvement claim.

## 7. Macondo / Quackle / BestBot comparison

Sources the vault says were opened on 2026-10-13:

- Quackle commit `35e11bb21a3b`, README and selected files (`generator.h`, `endgame.cpp`, `LICENSE`, lexicon copyrights). Review: `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`.
- Macondo commit `14c080b57608`, plus the project homepage and selected endgame files (`transposition_table.go`, parts of `solver.go`). GPL-3.0. No word graph in the git tree.
- BestBot announcement: `https://blog.woogles.io/posts/2025-03-10-bestbot-its-here/`, author line RobbinSteif, 10 March 2025. Comparison note: `ARCHITECTURE_COMPARISON_2026-10-13.md`.
- Macondo homepage `https://domino14.github.io/macondo/` and the Quackle README were fetched again in session 17.

This audit did **not** re-fetch those pages or re-read those commits. The table below is the project's recorded review, not a new independent reading. Cells marked unknown were unknown to the project.

| Technique | This engine | Quackle (as reviewed) | Macondo (as reviewed) | BestBot article |
| --- | --- | --- | --- | --- |
| Move generation | Implemented. Anchor trie, not GADDAG. | GADDAG named. Full walk not read line by line. | User `.kwg`. Generator body not read. | Unknown |
| Leave evaluation | Implemented, frozen placeholder. HY-001 inconclusive. | Strategy files exist. Leave files were not opened. | Homepage claims exhaustive leaves, "slightly better than Quackle," and no machine learning. Claim, not our measurement. Files not copied. | Cares about score and leave. Learned vs hand-tuned unknown. |
| Multi-ply search | Partial. One opponent reply, then stop. | Midgame simulator not read this pass. | Homepage: multi-core Monte Carlo. Depth per sim not on that page. | "At least five moves ahead." No branching factor or trial count. |
| Monte Carlo | Partial. 4 samples of the unseen multiset by default. | `sim.h` exists. Model not read. | Stated on the homepage. Algorithm not read. | The five-move sentence is the only concrete search claim. |
| Opponent rack sampling | Implemented. Uniform unseen multiset. No inference. | Unknown from the README. | "Infer" mentioned. Algorithm not read. | Unknown |
| Candidate pruning | Implemented. Top 6 by equity after full generation. | Kibitz length default 10 in `generator.h`. | Not stated on the homepage. | Unknown |
| Win probability | Absent | Not in the README | Not on the homepage. Their missing-features note says Quackle pre-endgame heuristic values did not help them. | "More than total equity" is not a formula. |
| Pre-endgame | Absent. Bag must be empty and total tiles ≤ 6. | Not the same as their endgame playout. | Homepage: fully exhaustive 1-in-the-bag. 2-in-the-bag listed as missing. | Unknown |
| Exact endgame | Implemented inside the cap, pass included, no exchanges. | `Endgame::solve` uses a static playout after the first move. No TT in `endgame.cpp`. | Exhaustive minimax, alpha-beta, iterative deepening, multithreading (homepage plus source notes). | "Every option," then "almost every option," with limits. Algorithm unknown. |
| TT semantics | Implemented without bound flags. Key includes absolute scores. | No TT in the endgame file reviewed. | `TTExact` / `TTLower` / `TTUpper`. Not re-opened in session 17. | Unknown |
| Parallelization | Absent | Not in the README | Homepage states multi-core sim and endgame threads, and about 70 games/s self-play on a 2017 iMac. Their claim. | Slow enough for a human to think. No seconds figure. |
| Training data | None. `model_cards/` is a placeholder. | Not stated | Homepage: no machine learning | "AI-driven" names no dataset |
| Performance measurement | Our own paired matches and microbenchmarks | Not compared | Not run here | No figure to compare |
| Licensing | No project license chosen. ENABLE redistributable as public domain with credit. | GPL-3.0-or-later for the program; lexica separate | GPL-3.0. KWG files user-supplied. CSW24 is an option, not included. | No source in the post |

Nothing from those trees was copied. Do not vendor Collins or NASPA lists. Do not treat Macondo's "slightly better than Quackle" or BestBot's five-move sentence as a measured gain for this engine.

## 8. Rules and tournament readiness

Audit document: `AI_Vault/RULES_COMPLIANCE_AUDIT_2026-10-11.md`. Governing text: WESPA Game Rules Version 5.1, issued 14 November 2021, `https://wespa.org/docs/Rules-V5.1.pdf`. Tournament gaps: `WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md`. The 2026-10-11 audit re-read §3.2, §5.1.4, §5.2, and Appendix 1 scoring. This status export did not re-download the PDF.

| Topic | Current state |
| --- | --- |
| Ruleset assumption | WESPA-shaped mechanics on whatever lexicon is loaded. Default endgame `wespa_double` (WESPA §5.1.4(a)(i)). `transfer` selects §5.1.4(a)(ii). |
| Game end | Empty rack after a play, or six consecutive zero scores (§5.2). Two passes do not end the game. That matches V5.1 §1.1(b)(ii) rather than the older Appendix 1 double-pass ending. |
| Challenge | Not implemented (D-005). Illegal words are rejected before placement. A phony cannot stand. That is engine adjudication, not WESPA §3.10. |
| Clock / overtime | Not implemented (D-006). V5.1 makes a timer mandatory (25 minutes standard, 10 points per minute overtime, forfeit at 10 minutes). |
| Resignation | Not implemented. V5.1 §5.7 is an emergency margin. |
| Exchange | Allowed only with at least 7 tiles in the bag. Draw-before-return is implemented. |
| Turn limit | `TURN_GUARD=120` is a software stop. It does not settle racks and is excluded from match aggregates. A legal game can hit it. |
| Rack settlement | Playout and six-zero deduction are implemented and tested. |
| Lexicon | ENABLE. V5.1 Appendix 2 names Collins Official SCRABBLE Words, 5th edition, 2019. The PDF does not name CSW24. Mechanical tests do not make ENABLE words tournament-legal. |
| Challenge penalty | Blocked on a human choice among V5.1 §3.10.13(b) options: +5 per word, +5 per turn, double challenge, free challenge, or a 10-point variant. The project refused to invent a default. |

**Not tournament-ready.** Core scoring and the two play-out adjustments are in better shape than the procedural rules. Compliance with WESPA V5.1 is partial even before the lexicon mismatch.

## 9. Performance and resource profile

HY-016's required profile has **not** been run. There is no measurement, on the current tree, of one `SearchAgent.choose` that splits time into root generation, sampling, reply generation, and `solve_exact` for an opening, a crowded midgame, and an empty bag with more than 6 tiles, in both backends.

What does exist is older, and it is not that profile.

| Measurement | Python | Native | Notes |
| --- | --- | --- | --- |
| Opening decision, seed 7, 5×4, single suite (session 7 JSON) | 1.18 s, 16.9 replies/s, `H8 PIBAL 20`, 872 root moves | 1.30 s, 15.4 replies/s, same move | Cold native run slower |
| Opening after warmup (EX-010 prose only) | 1.19 s, 16.8/s | 0.13 s, 160/s | Not in the JSON |
| Crowded midgame, single suite JSON | 4.18 s, 4.8/s, `7G FACT 27`, 373 root moves, max reply list 19,036 | 0.22 s, 89.9/s, same move | |
| Crowded repeated (EX-010 prose) | 3.51 ± 0.13 s, 5.7/s | 0.23 ± 0.01 s, 87.6/s | ~15× |
| Isolated crowded reply (EX-010 prose) | 31.2 ms/call | 1.15 ms/call | ~27× |
| EX-008 crowded reply | 30.0 ms | 1.34 ms | ~22× |
| Full match, EX-014, 6×4, native | Not run this design | 4.41 s/game control, 4.48 s/game treatment | 40+40 games, no truncation |
| EX-012 match | ~40 s/game | Not labeled | Python-scale walls |
| Empty-bag position above 6 tiles | Not profiled | Not profiled | EX-014 only shows the terminal branch was rare |

Session 4 profile (Python, before native): trie `walk` dominated crowded `choose`; cross masks and scoring were next; leave and sampling were not in the top costs. Session 2 opening profile: the same generator bottleneck. Those profiles predate native max-score and predate EX-014. They do not describe today's native reply path as a fraction of a full game.

Memory: the machine has 27.7 GB RAM and had about 9 GB free during this audit. No engine memory budget or peak-RSS figure is recorded. The native trie is one process-wide mutex. The web store is in-process.

Variance: single-suite benchmark JSON files are one run each. The repeated EX-010 numbers live in markdown. Match walls are totals, not per-decision profiles.

### Is the evidence enough to choose the next strength idea?

No.

| Option | What we know | What is missing |
| --- | --- | --- |
| Deeper Monte Carlo | Utility rewrites moved 3 games (EX-013) and 1 game (EX-014). BestBot's five-move sentence is not our measurement. | Time share of a deeper ply. A preregistered depth, policy, and cap. |
| Better rollout policy | Three policies tested. All inconclusive vs heuristic. Reply-side going-out is untested as a match. | A hypothesis that names the omitted term and a sample large enough for a rare event. |
| Better leave values | HY-001 inconclusive. Table is frozen. | A legal corpus and a locked test set. Foreign leave files are GPL or unpublished and were not shown to help on ENABLE. |
| Pre-endgame search | Macondo publishes 1-in-the-bag exhaustive search. We have not counted how often one tile remains in our matches. | That frequency, plus an information-set definition. Do not raise the tile cap to fake it. |
| More performance work | Native replies are much faster on the crowded fixture. Root generation is still Python. Another cache was already a non-result (EX-006). | The three-position profile, or the work repeats a cache bet. |
| Exact-solver correctness | No failing root on the oracle set. The cutoff store is still untyped. | A position where the root disagrees, or an explicit decision that the residual risk is accepted. |

## 10. Open risks and blockers

Ranked by what actually blocks the next honest experiment. Severity is for this research program, not for a shipped tournament product.

1. **No decision-time profile on the current tree.** Strength, performance, and research-priority issue. Evidence: HY-016 text and section 9. Blocks a justified choice of deeper search versus anything else. Next evidence: the three-position profile in both backends. Does not by itself block a correctness fixture.

2. **Search remains behind the local heuristic, and small utility edits do not move it.** Strength. Evidence: EX-012/013/014, 17–23, mean spread about −31, paired intervals that include 0. Blocks any claim of a stronger agent. Next evidence: a preregistered intervention whose interval clears its own bar.

3. **EX-014 (and earlier matches) are not reproducible from the recorded Git revision.** Reproducibility. Evidence: section 2 and section 6. Blocks handing the treatment to someone who only has `5365d37`. Next evidence: a commit or a patch that hashes to the recorded `agents.py` digest, plus hashes of the other dirty engine files. This audit did not commit.

4. **Transposition-table values have no bound flag.** Correctness, residual. Evidence: `endgame.py` stores `best` after `alpha >= beta`; oracle found no root mismatch on its set; one stored cutoff was 19 against a true 5. Does not block matches that keep the 6-tile cap. Blocks raising the cap or calling the solver proven. Next evidence: a failing root, or a written acceptance of the residual risk.

5. **Reply-side going-out is unscored.** Strength and model gap. Evidence: preregistration section C and `KNOWN_LIMITATIONS.md`. The one-ply value can charge a reply score where the rules would settle `2 * face(leave)`. EX-014 forbade adding it under that id. Blocks treating EX-014 as a full endgame-utility fix. Next evidence: a new preregistration, not a silent edit.

6. **ENABLE versus CSW24 / CSW 2019.** Rules and licensing. Evidence: D-002, attribution file, WESPA Appendix 2. Blocks any tournament-lexicon claim. Does not block ENABLE research. Next evidence: a local licensed file the user is allowed to load, named in the report. Do not vendor it.

7. **No challenge, clock, overtime, or resignation.** Rules. Evidence: D-005, D-006, WESPA gap note. Challenge is additionally blocked on a human penalty choice. Blocks tournament readiness. Does not block engine-vs-engine research under D-005.

8. **No external-engine match.** Strength. Evidence: registry's last line. Blocks any ranking against Macondo, Quackle, or BestBot. Next evidence: a legal, preregistered comparison that does not copy GPL code or a restricted lexicon.

9. **Leave data.** Strength and licensing. Placeholder table, HY-001 inconclusive, foreign files not licensed for copying. Blocks a leave refit. Next evidence: a named source and a locked split.

10. **Native versus Python gaps.** Performance and labeling. Root generation is Python. `max_equity` ignores the native walker. EX-011/012/013 JSON files omit `movegen_backend`. The opening 9.5× figure is prose. Blocks attributing match speed and blocks claiming full-generator parity. Next evidence: the profile, and backend labels on any new match.

11. **Uncommitted tree.** Reproducibility and operations. Twenty modified and twelve untracked files, including the only copy of the EX-014 treatment and the analysis UI. A crash or a checkout of HEAD drops the treatment. Next evidence: a human decision to commit. Not done here.

12. **Web QA.** Product. API tests pass. Browser behavior of the uncommitted landing, play, and analyze pages was not exercised in this audit. Blocks a UI-complete claim. Does not block search research.

**Single most valuable next action:** the three-position profile, then a preregistration only if the numbers support a deeper rollout. Reason: the last three strength experiments changed the scalar and barely changed games, while the cost of looking further ahead is unmeasured on this tree. Writing bound flags without a failing root violates D-015. Implementing challenge without a penalty choice violates the WESPA note. Committing the tree is necessary housekeeping and should happen before more experiments, but it does not tell anyone which algorithm to try.

## 11. Prioritized roadmap

### Immediate (next session)

**Task:** Profile one `SearchAgent.choose` at the current defaults (`max_score`, `legacy`, exact endgame on, 6×4) on three positions: the existing opening fixture, the existing crowded fixture (`after_one_greedy_opening`), and one empty-bag position with more than 6 tiles on the two racks. Repeat with `SCRABBLE_NATIVE=1`. Record wall time and the share spent in root `generate_plays`, sampling, reply generation, and `solve_exact`.

Preconditions:

- Do not edit the rollout formula first.
- Do not overwrite EX-014 JSON.
- Prefer writing new profile artifacts under a new filename.
- The dirty tree is the code under test. Record SHA-256 of `agents.py`, `moves.py`, `endgame.py`, and `game.py` in the note.

Acceptance:

- Three positions × two backends, with the same chosen move if the backend is not supposed to change decisions.
- A table of seconds and call counts, not a prose impression.
- An explicit statement of whether a five-ply or two-ply extension fits a named per-move budget.

Stopping conditions:

- Do not implement HY-016 in that session.
- Do not change defaults.
- Do not add a cache or a GADDAG because the profile "looks slow" until a separate preregistration exists.
- If the empty-bag fixture is inside the 6-tile cap, it is the wrong fixture. Build one above the cap.

### Near term (next 3–5 sessions)

1. Snapshot the dirty tree (human commit) so later experiments name a revision that contains the code. This is a prerequisite for any new match, not a research result.
2. Preregister HY-016 only after the profile. Fix depth, rollout policy, seed pairing, runtime cap, and the adoption bar before any game. Keep hidden racks hidden. Keep exact endgame on.
3. If the profile says reply generation is still almost all of the time, a deeper ply is a performance project first. If root Python generation dominates even with native replies, more Monte Carlo samples will not scale until that root walk is cheaper or the candidate cap is an explicit experiment.
4. Keep the endgame oracle. Add bound flags only with a failing root (D-015).
5. Count, from existing match JSON histories if they contain enough state, or from a new instrumented run, how often the bag has 0, 1, or 2 tiles. That count decides whether pre-endgame search is frequent enough to matter. EX-014 histories were not requested (`include_history` defaults off), so this count is not in the EX-014 files.
6. Leave a reply-side going-out hypothesis unwritten until someone wants that claim. It is a different experiment from HY-016.
7. Challenge mode stays blocked on the penalty choice.

### Longer term

- Stronger search: only after a profile and a preregistration. Deeper simulation is the leading idea because scalar tweaks failed, not because BestBot's post measured our engine.
- Leave evaluation: a new table needs its own data and a frozen test set. D-007 still blocks fitting the HY-001 games. GPL strategy files are not a drop-in.
- Endgame: stay exact inside the cap. A higher cap or a 1-in-the-bag solver needs an information set (the unseen tiles are not a known rack while the bag is nonempty) and a profile of `solve_exact`. Quackle's static playout is not a substitute.
- Tournament compliance: penalty choice, then challenge state (hold, draw timing, zero-score on a successful challenge), then clock. Lexicon stays a separate licensed file.
- External comparison: a match against a built engine the user is allowed to run, on a lexicon both sides may use, with seeds and a pre-registered margin. Not a claim from architecture diagrams.
- CSW24: only if a licensed local path exists. Results must name the file. ENABLE numbers do not transfer.

Must-do before a strength claim: reproducible source, preregistration, paired interval, backend label, no overwrite of old JSON. Optional: GADDAG, multi-core, win probability, bound flags without a witness, default-on native.

## 12. Recommended next task

Profile `SearchAgent.choose` on an opening, a crowded midgame, and an empty-bag position above 6 tiles, in Python and with `SCRABBLE_NATIVE=1`. Write the times down. Preregister HY-016 only after that, with depth and a runtime cap fixed in advance. Do not change `rollout_utility`. Do not rerun EX-013 or EX-014. Do not vendor CSW.

## 13. Source-of-truth file index

Vault root: `C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\`.

Read for this export:

- `README.md`, `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, `SESSION_LOG.md`, `DECISION_LOG.md`, `EXPERIMENT_REGISTRY.md`, `HYPOTHESES.md`, `ARCHITECTURE.md`, `KNOWN_LIMITATIONS.md`, `DEVELOPMENT_IMPROVEMENT_PROTOCOL.md`, `ENGINEERING_LESSONS.md`, `BUG_LEDGER.md`, `LICENSING_AND_DATA.md`
- `ARCHITECTURE_COMPARISON_2026-10-13.md`, `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`
- `RULES_COMPLIANCE_AUDIT_2026-10-11.md`, `WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md`, `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`
- Checkpoints: `session_checkpoints/2026-10-10.md` through session 17, including `2026-10-11-rules-audit.md` and `2026-10-13-session15.md`, `session16`, `session17`. Earlier checkpoints were used via the session log rather than quoted line by line.
- Experiment preregistrations and results: EX-006 through EX-014 markdown, HY-005 preregistration, HY-001.json, HY-002.json, all `EX-011`/`EX-012`/`EX-013`/`EX-014` JSON files, search benchmark JSON files listed in section 5, profile interpretations.

Also on disk and not fully quoted: `BASELINE_RESULTS.md`, `BENCHMARK_PROTOCOL.md`, `STACK_DECISION.md`, `REPRODUCIBILITY.md`, `RISK_REGISTER.md`, `MASTER_PLAN.md`, `PROJECT_CHARTER.md`, `RESEARCH_INDEX.md`, `RESEARCH_LOG.md`, `CROSS_GAME_INSIGHTS.md`, `CHANGELOG.md`, `MEMORY_SCHEMA.md`, placeholder READMEs under `datasets/`, `model_cards/`, `decisions/`, `papers/`, `references/`.

Code paths cited: `scrabble_engine/{agents,analysis,benchmark,board,cli,endgame,evaluate,game,lexicon,match_eval,move_gen_context,moves,native_bridge,rules,search_benchmark,search_stats,tiles,web_server,web_state}.py`, `scrabble_native/src/*.rs`, `tests/test_*.py`, `lexicons/enable1.txt`, `lexicons/ENABLE_ATTRIBUTION.txt`.

Authoritative when notes disagree:

- Git status and file bytes over a checkpoint's branch name.
- JSON `games_detail` over a rounded sentence, when both exist.
- Current `native_bridge.py` over the EX-008 description of the trie key.
- Session-17 addendum over the preregistration's "not implemented" opening.
- A paired interval that contains 0 over a positive point estimate.

## 14. Uncertainties and facts that could not be verified

- This audit did not re-download the WESPA PDF or the BestBot, Macondo, or Quackle pages. Those comparisons are as current as the 2026-10-13 vault notes.
- EX-010's repeated-run means (opening 0.13 s, crowded 3.51 ± 0.13 s vs 0.23 ± 0.01 s) are not in a JSON file. The single-run JSON contradicts the opening speedup (native 1.30 s vs Python 1.18 s).
- EX-008's 22× microbench is markdown only.
- EX-011/012/013 `git_revision` does not identify the dirty tree. No digest was stored. The EX-014 control matching all 40 EX-013 control spreads supports the `legacy` path, not the whole tree.
- Files other than `agents.py` were not hashed at EX-014 match time. Equality now is an inference from the results note plus the fact this audit did not edit them before the 15:10 hashes.
- How often EX-014 called `solve_exact` is not in the JSON.
- Session 9 search-vs-heuristic 9–0–11 and heuristic-vs-greedy 13–1–6 have no JSON artifact in `experiments/`.
- The 787 + 292 oracle counts were not re-derived this audit. The oracle tests passed as part of the suite.
- Browser behavior of the current uncommitted UI was not exercised. A web server process from an earlier session may still have been bound to port 8765.
- pytest's default `-q` capture omitted the "N passed" line; the counts 135 and 1 come from the rerun with `-o addopts=`.
- No peak memory, no per-decision profile on the EX-014 tree, and no HY-016 run exist.
- A positive paired mean is not evidence of improvement when the preregistered interval contains 0. That applies to EX-012 (+10.15), EX-013 (+2.125), and EX-014 (+0.10).
