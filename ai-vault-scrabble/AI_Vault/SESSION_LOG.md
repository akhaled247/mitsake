# Session log

## 2026-10-10

- Inspected the machine. Python 3.13.14 and git were present. Rust, Go, and C++ compilers were not. No NVIDIA GPU.
- Downloaded ENABLE. Did not download CSW24.
- Wrote the engine and tests. First `pytest` run: 31 passed, 2.55 s. After the one-game interval fix: 33 passed, 2.22 s.
- Timed ENABLE: load 1.027 s, opening 672 moves in 0.038 s, one game 2.42 s.
- Preregistered HY-001 (30 games) and HY-002 (20 games), then ran them. HY-001 inconclusive (16/1/13, score-rate 0.55). HY-002 greedy won 20/20, mean spread +403.
- Search probe on the seed-7 opening: 1.938 s, `H8 PIBAL 20`.
- Demo game seed 7, heuristic vs greedy: 444–325, heuristic went out. Not part of HY-001.
- Fixed one-game summaries so they emit null instead of NaN. Patched `sample_game.json` in place. Did not rerun the 30- or 20-game files.

## 2026-10-10 (session 2)

- Read vault checkpoint; `pytest` 33→40 passed.
- cProfile `analyze` 5×4 on `sample_opening.json` (before/after artifacts in `experiments/`).
- D-008 optimizations: board tile count, trie `cross_letter_mask`, generator `enforce_connection=False`, `get_cached_lexicon`.
- `SearchAgent.last_stats`; `search_benchmark` suite → `search_benchmark_suite.json`.
- `endgame.solve_exact` (bag empty, both racks known) + tests.
- Agent-only search opening: 1.395 s, 14.3 reply gens/s (was ~1.94 s / ~10/s).

## 2026-10-10 (session 3)

- Reproduced EX-005 benchmark → `search_benchmark_suite_session3_baseline_2026-10-10.json` (40 tests).
- EX-006: `move_gen_context` + lazy board fingerprint; 42 tests; after benchmark `search_benchmark_suite_session3_after_board_ctx_cache_2026-10-10.json`.
- Rack play-list cache: 0/20 collisions seed 0. Context hits 15/21, no material wall-time win.
- HY-005 top-K preregistered, deferred (no generation savings).

## 2026-10-10 (session 4)

- `pytest` 43→45 passed.
- Reproduced benchmark → `search_benchmark_suite_session4_baseline_2026-10-10.json`.
- cProfile crowded position (`scripts/profile_crowded_search.py`) → `profile_crowded_after_greedy_2026-10-10_session4_*`.
- EX-007: `generate_plays_max_score` + `placement_score_total`; crowded search 5.04→3.58 s, same moves; → `search_benchmark_suite_session4_after_EX007_2026-10-10.json`.
- Rust/Go: not installed; deferred pending EX-008-style prototype (profile shows Python trie walk still dominant).

## 2026-10-10 (session 5)

- Verified 45 tests; reproduced benchmark → `search_benchmark_suite_session5_verify_2026-10-10.json`.
- EX-009: `TrieNode.edges`, rack `list[27]` in `walk` → crowded 3.77→3.44 s, same moves; `search_benchmark_suite_session5_after_EX009_2026-10-10.json`.
- Preregistered EX-008 native prototype (`EX-008_native_movegen_preregistration.md`); rustc/go still absent.

## 2026-10-10 (session 6)

- Verified 45 tests; installed rustc/cargo 1.99.0 from existing rustup (`%USERPROFILE%\.cargo\bin`).
- Built `scrabble_native` (PyO3 0.22) via maturin; 49 tests (45 + 4 parity).
- EX-008: parity on opening, crowded, empty board, 100×3 property racks; `SCRABBLE_NATIVE=1` full suite pass.
- Microbench `scripts/benchmark_native_reply.py`: Python ~30 ms/call vs native ~1.2 ms/call (~25×), gate ≥1.5× pass.
- Opt-in routing in `moves.generate_plays_max_score`; trie reload per lexicon key (fixes test-order OnceLock bug).

## 2026-10-10 (session 7)

- `pytest` 49/49 (Python and `SCRABBLE_NATIVE=1`).
- EX-010: `search_benchmark` Python vs native on opening + crowded (seed 0, 5×4); artifacts `search_benchmark_suite_session7_*_2026-10-10.json`.
- Crowded: search wall ~3.51 s → ~0.23 s native (5-run mean), ~88 reply gens/s, same `7G FACT 27` and reply totals as session 5.
- Opening: ~1.19 s → ~0.13 s native (repeated); same `H8 PIBAL 20`.
- Microbench reproduced (`PYTHONPATH=.`): ~27× per-call crowded reply gen.
- D-011 unchanged (opt-in). UI architecture planned; not implemented.

## 2026-10-10 (session 8)

- Implemented localhost UI: `scrabble_engine/web_server.py`, `web_state.py`, `web/` static assets, `tests/test_web_api.py`.
- `python -m scrabble_engine.web_server` on 127.0.0.1:8765; JSON API over `Game` / `public_view` serializer (human rack only).
- `pytest` 58 passed, 1 skipped; native mode same.
- HTTP smoke: health, new game, rack size 7, no opponent rack in state. No interactive browser test in session.

## 2026-10-10 (session 9)

- Confirmed UI/API functional (pytest + HTTP mini-game); no browser QA.
- ENABLE baselines (20 games, seed 20261010): search underperforms heuristic and greedy.
- EX-011/HY-012: exact endgame in `SearchAgent` (≤6 tiles, empty bag); match_eval harness; vs greedy 11–1–8 vs control 10–2–8 — inconclusive per +0.10 score-rate bar.
- Tests 62 passed, 1 skipped (native parity OK).

## 2026-10-10 (session 10)

- Start: dirty master; `pytest` **62 passed**, 1 skipped.
- Traced SearchAgent: equity candidate filter vs `score − max_reply_score + leave` and greedy max-score replies — **mismatch confirmed**.
- EX-012/HY-013 preregistered; added `reply_eval` + `match_eval --search-reply-eval`.
- 40-game paired vs heuristic: control 17–0–23, treatment 18–0–22; paired Δspread +10.15 — **inconclusive** (below +12 / 22-win bar).
- Tests end: **65 passed**, 1 skipped (Python + `SCRABBLE_NATIVE=1`).

## 2026-10-11 (session 11)

- EX-013/HY-014 preregistered (`rollout_utility` on max_score reply path).
- Process cleanup: stopped duplicate `match_eval` PID 40384 and stale EX-011 PID 45148; left protected EX-013 python control PID 34984 and `web_server` PID 16500 running. `EX-013_search_vs_heuristic_control_python_2026-10-11.json` hash unchanged during cleanup.

## 2026-10-11 (rules compliance audit)

- Read vault docs, traced `rules.py` / `game.py` / `moves.py` / web API; WESPA V5.1 PDF re-fetched for §3.2, §5.1.4, §5.2, App.1 scoring.
- `python -m pytest -q`: **71 passed**, 1 skipped (before and after fix); `SCRABBLE_NATIVE=1` same.
- Added `tests/test_game.py::test_rejected_play_leaves_state_unchanged`.
- Report: `AI_Vault/RULES_COMPLIANCE_AUDIT_2026-10-11.md`. No engine rule logic changed. EX-013 processes not touched.

## 2026-10-12 (session 11 close — EX-013)

- Verified EX-013 primary artifacts (40/40 control + treatment) and Python control replication; no Python treatment file; no `match_eval` jobs at close.
- Recomputed summaries from raw `games_detail`; pairing on seeds and start alternation OK. Python control matches fast control on all 40 spreads.
- Paired Δspread (treatment − control): **+2.125** (95% CI −5.3 to +9.6); **18–0–22** vs **17–0–23**; 3/40 games changed spread. **Inconclusive** → default `rollout_utility="legacy"` (D-013).
- Results: `AI_Vault/experiments/EX-013_rollout_equity_utility_results.md`; checkpoint `session_checkpoints/2026-10-12-session11.md`.
- `python -m pytest`: **72 passed**, 1 skipped; `SCRABBLE_NATIVE=1` same.

## 2026-10-12 (session 12)

- Reconstructed state from vault, git (`master` @ `dc410ac`, dirty tree preserved), and tests. No commit.
- Blank movegen: independent window oracle plus hand scores in `tests/test_blank_movegen.py`. Python generator matched. No move-generation logic change.
- B-002: native trie cache used `(name, path)`, so in-memory lexicons shared one trie under `SCRABBLE_NATIVE=1`. Key is now `id(lexicon)`.
- D-014: 120-turn guard kept; `turn_limit` does not settle racks and is omitted from match aggregates. `match_eval` records `movegen_backend` and refuses an existing `--json-out` unless `--overwrite`.
- Lexicon loader: missing file and non-UTF-8 raise `ValueError`; cache reloads when size or mtime changes. ENABLE remains the development list.
- WESPA V5.1 PDF re-read. Challenge not implemented. Penalty choice required. Appendix 2 names CSW 2019, not CSW24.
- `python -m pytest`: **97 passed**, 1 skipped; `SCRABBLE_NATIVE=1` same.

## 2026-10-12 (session 13)

- Search-objective audit. No production search change, no match, no commit. Report: `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`.
- Git unchanged at `master` / `dc410ac`, dirty tree preserved. `scrabble_native` imports. Web server PID 16500 still listening on 127.0.0.1:8765; not stopped.
- EX-013 JSON recomputed: paired mean +2.125, SE 3.788, 95% CI −5.30 to +9.55, 3/40 games changed. Adoption bar not met. D-013 left as written.
- B-003 opened: exact solver omits a voluntary pass. Witness spreads −5 (pass) vs −18 (solver). Detector test is xfailed. 40 random empty-bag positions matched an independent minimax on the solver's current action set (0 mismatches).
- `python -m pytest -q --tb=line`: **106 passed**, **1 xfailed**, **1 skipped**. Same with `SCRABBLE_NATIVE=1`.

## 2026-10-12 (session 14)

- B-003 fixed. `endgame._legal_actions` appends `pass_move()` after `generate_plays`. Exchanges not added. `EXACT_ENDGAME_TILE_THRESHOLD` stays 6. Search defaults stay `reply_eval="max_score"` and `rollout_utility="legacy"`.
- Removed the `xfail` on `test_exact_solver_selects_the_better_pass`. Expected result left at pass and spread −5. Rules oracle still expects −5 versus a best play spread of −18.
- `python -m pytest -q tests/test_search_objective_audit.py`: 10 passed.
- `python -m pytest -q tests/test_endgame.py tests/test_search_endgame.py`: 6 passed. The CATS hook still wins when the zero-count is 0.
- `python -m pytest -q --tb=line`: **107 passed**, **1 skipped**.
- `SCRABBLE_NATIVE=1` then the same full command: **107 passed**, **1 skipped**. Variable was unset before and was unset after. Native extension was already importable. No rebuild.
- No `match_eval`. EX-013 artifacts and D-013 unchanged. Transposition-table cutoff in `solve_exact` left unresolved. Git still `master` at `dc410ac`. No commit. Web server not touched.

## 2026-10-13 (session 15)

- Fresh read of the vault, checkpoint 14, and `git` at `master` / `dc410ac`. Dirty tree kept. No match, no native rebuild, web server untouched. Defaults stay `reply_eval="max_score"` and `rollout_utility="legacy"`.
- B-003 detector has no `xfail`. Independent minimax matched `solve_exact` on the hook, the pass witness, the loose-cutoff `IB`/`OC` position, and 787 + 292 random empty-bag positions. No root mismatch, so no bound flags (D-015).
- Shared `memo` returned the wrong spread when `root_player` or the lexicon changed. Key now includes both. `Lexicon.cache_token()` also replaced `id()` and `(name, path)` on the native trie and the cross-mask cache (B-004). Before that fix, native full `pytest` failed the opening count 8 vs 872.
- Quackle `35e11bb21a3b` and Macondo `14c080b57608` reviewed from source listings and the files named in `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`. No word list downloaded.
- `python -m pytest -q --tb=line`: **112 passed**, **1 skipped**. Same with `SCRABBLE_NATIVE=1` after B-004. Checkpoint `session_checkpoints/2026-10-13-session15.md`.

## 2026-10-13 (session 16)

- Preregistered EX-014 / HY-015. Document: `experiments/EX-014_root_playout_spread_preregistration.md`. No change to `rollout_utility`, no `match_eval`, no search run.
- Fixture `test_one_ply_legacy_omits_the_playout_bonus` still passes. Legacy value 2. `Game.apply` score difference 22. The 20-point gap is `2 * Q` face value (10). Reply on that fixture is 0.
- Git left at `master` / `dc410ac`. Dirty tree preserved. No commit.
