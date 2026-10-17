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

## 2026-10-13 (session 17)

- Preflight: branch `main`, HEAD `5365d37`, not the session-16 note of `master` / `dc410ac`. That commit contains the session-16 vault. Dirty web, analysis, and `rules.py` direction handling were left in place.
- Audit: `_settle_playout` gives `ΔS = move.score + 2V` for both `wespa_double` and `transfer`. The 1+1 audit fixture is inside `public_view_exact_eligible`, so `SearchAgent` does not roll it out. An empty bag with 8 rack tiles does reach `_rollout_trial_value` with exact endgame still on. Treatment implemented only on that predicate.
- `tests/test_root_playout_spread.py`: 15 passed. Full `python -m pytest -q --tb=line` exit 0, one skip marker. Same with `SCRABBLE_NATIVE=1`, exit 0, one skip marker. Collection lists 136 tests.
- EX-014 match, native, 40+40, seed 20261010. Control 17–0–23, mean spread −30.95, 176.381 s. Treatment 17–0–23, −30.85, 179.206 s. Paired mean +0.10, SE 0.10, 95% CI −0.096 to +0.296. 1/40 games changed. Wall ratio 1.016. Inconclusive. D-016. Default stays `legacy`.
- Fresh control spreads match all 40 rows of the EX-013 control file. That file was not reused as the arm.
- BestBot post (2025-03-10) read. Macondo homepage and Quackle README re-fetched. Comparison: `ARCHITECTURE_COMPARISON_2026-10-13.md`. Next proposal is HY-016, not preregistered.
- No commit.

## 2026-10-13 (session 18)

- Phase 0: snapshot `research_snapshot_2026-10-13_session18_2026-10-13_152528/`. HEAD `5365d37`, dirty tree preserved.
- Profile: `profile_search_three_positions_2026-10-13_session18_python.json` and `_native.json`. Reply generation ~88–99% of wall at 6×4 on opening/crowded; exact solver not used on these fixtures.
- EX-015 / HY-018: `pair_trial_samples` opt-in. Control 17–23, −30.95 (matches EX-014 control). Treatment 19–21, −1.00. Paired Δ +29.95, 95% CI −13.4 to +73.3, 40/40 games changed spread. Inconclusive; D-017; default false.
- Tests: full suite pass Python and native (two skips).
- No commit.

## 2026-10-13 (session 19 — comms protocol)

- Installed `COMMS_PROTOCOL.md` v1 and `.cursor/rules/scrabble-comms.mdc`. Updated README preflight, `MEMORY_SCHEMA.md`, `CHANGELOG.md`. Validation examples and handoff token estimate in protocol doc.
- No engine or experiment runs. Dirty tree preserved. No commit.

## 2026-10-13 (session 19 — EX-016)

- Snapshot `research_snapshot_EX-016_2026-10-13_154541/`. Implemented `search_sampling.py`, `isolated_trial_sampling` opt-in, tests `test_isolated_trial_sampling.py`.
- Profile EX-016 control/treatment Python + native. Prereg `EX-016_isolated_crn_preregistration.md`.
- Match native 40+40: isolated control +1.60 spread, treatment −0.65; paired Δ −2.25, 95% CI −35.0 to +30.5. Mechanism probe: CRN lowers unique choices on 2/3 fixtures. **Reject** D-018. Combined wall 951.7 s > 700 s prereg ceiling.
- Tests: full suite pass Python and native (two skips). No commit.

## 2026-10-13 (session 21 — EX-017 profile gate)

- Snapshot `research_snapshot_EX-017_pre_impl_2026-10-13/` (agents.py sha256 `ff577f1e…`). Opt-in `rollout_depth=2`, cap 2500 ms, tests `test_depth2_rollout.py`. Defaults stay depth 1.
- Pytest exit 0 both backends: 163 collected, 2 skipped.
- Native profile wall ratio **3.878** (7.381 s / 1.904 s) > 2.05. Combined runtime estimate ~2448 s > 1200 s. **No match.** D-019.
- Next: HY-019 cheap best-play before any depth-2 rematch. No commit.

## 2026-10-13 (session 22 — EX-018 best-play)

- `generate_plays_best` Python + native; depth-2 reply/counter in `agents.py`. Parity tests `test_best_play.py`.
- Pytest exit 0 both backends: 171 collected, 2 skipped.
- Native profile ratio **1.025**; runtime estimate ~1016 s. Gates pass. **No match** (EX-018 mechanism scope). D-020. HY-020 deprioritized. No commit.

## 2026-10-13 (session 23 — EX-019 / EX-020)

- Preregistered EX-019. `agents.py` SHA-256 still `bef261e9…` (matches EX-018 profiles), so the profile was cited, not re-run.
- Pytest exit 0 both backends: 171 collected, 2 skipped.
- EX-019 native 40+40, seed 20261010. Control wall 485.11 s, spread −30.95, identical to EX-014 control. Treatment wall 876.27 s, spread −5.70. Combined **1361 s > 1200 s**. **Invalid** (D-022). Observed paired mean +25.25, 95% CI −16.53 to +67.03, not a verdict.
- EX-020 prefix, 4 games, seed 20261050: 51.62 s + 98.91 s, ×10 = **1505 s > 1200 s**. No confirmatory match (D-023).
- No commit. Dirty tree preserved. EX-017 snapshot untouched.

## 2026-10-13 (session 24 — EX-021 / EX-022)

- EX-021 audit, 4 games, seed 20261120, native. Override rate 0.596. Heuristic outside top 6: 0. Branch 1.
- Opt-in `equity_lead_floor`. `T=9.55` from the median override lead on seed 20261130 (45 leads), frozen before the match.
- Pytest exit 0 both backends.
- EX-022 40 games, seed 20261160. Control mean spread −5.875. Treatment −0.675, 95% CI −31.28 to +29.93. Combined wall 1339.8 s. **No adoption** (D-024). Win bar not met. No second `T`. No phase-5 aspects. No commit.

## 2026-10-14 (session 25 — EX-023 / EX-025)

- `equity_reply_flip` opt-in. Full 4-trial prefix ×10 = 1687 s, no match. Narrow match mean −23.6, wall 1525 s. One-trial full flip mean −36.3, wall 1438 s. Both miss. D-025. EX-024 not started. No commit.

## 2026-10-13 (session 26 — EX-026)

- Exact native replay of EX-021: 117/117 rows, 65/109 overrides. No match. D-026. Defaults unchanged.
- Reply term: 37/37 shared-rack overrides (HY-026). Shared racks: override rate 0.596 to 0.413 (HY-027).
- Champion registry HEAD corrected from stale `5365d37` to live `7991c7a`. No history rewrite. No commit.
- Python replay also exact. Same 109 decision records. Wall 845 s vs native 312 s. Pytest 188 passed, 2 skipped, both backends.

## 2026-10-14 (session 27 — EX-027)

- Isolated shared-rack vs independent samples preregistered before games (HY-028). Existing flags. No default change.
- Native prefix seed 20261310: 37.16 s + 48.73 s. ×10 = 859 s. CV 0.455. Conservative 1250 s > 1200 s. No 40-game match (D-027).
- Pytest: Python exit 0 (197 collected, 2 skips). Native 195 passed, 2 skipped, 80.66 s. No commit.

## 2026-10-14 (session 28 — EX-028)

- EX-027 recorded as STOPPED_AT_RUNTIME_GATE / NO_ADOPT. Conservative prefix 1250.1 s. No strength estimate. Preregistration not edited.
- EX-028 preregistered before replay. Predicted vs heuristic reply Spearman 0.0084, cluster CI −0.171 to 0.256. INCONCLUSIVE (D-028). Wall 22.42 s. No SearchAgent. No match. No commit.
- Pytest both backends: 203 passed, 2 skipped, exit 0. Python 94.23 s. Native 89.29 s.

## 2026-10-14 (session 29 — EX-029 / EX-030)

- EX-028 left as the reply-calibration result. Not rerun.
- EX-029 and EX-030 preregistered, then one native replay of EX-021. Wall 250.81 s. Rank order changed 96/109. Two-trial notation changes 56/109, override gap 0.266. No adoption (D-029, D-030). No match. No commit.

## 2026-10-14 (session 30 — EX-031)

- EX-031 preregistered before the pilot (HY-032). One-ply spread margin, search minus heuristic, positive favors search.
- Native pilot seeds 20261431–20261432: wall 134.297 s, 62 rows, 0 invalid, replay fingerprints matched. Projection 1611.56 s. Main not started (D-031). Margins not used.
- Pytest `tests/test_ex031_stage_margin.py`: 10 passed, exit 0. No engine change. No full suite. No commit.
- During the pilot, vault commit `4ee5c1e` recorded sessions 27–29. `agents.py` unchanged. Champion unchanged.
- EX-032 preregistered, not started. Heuristic-only trajectory. Seeds 20261510+.

## 2026-10-14 (session 31 — EX-032)

- Verified the EX-032 registration: seeds 20261510–20261527, 8-game minimum, EX-031 endpoint and stage bins, champion 6×4 with sampling flags false.
- Measured the heuristic-only pilot instead of reusing EX-031's 67 s/game. Wall 106.588 s including lexicon and one replay. Games 66.402 s and 38.326 s. Projection 1279.06 s. Main not started (D-032). Margins not used.
- Pytest `tests/test_ex031_stage_margin.py` and `tests/test_ex032_stage_margin.py`: 15 passed, exit 0. No engine change. No commit.
- EX-033 preregistered, not started. Main N=10 from the slow-game clock. Seeds 20261610+.

## 2026-10-14 (session 32 — EX-033)

- Pilot wall 65.752 s. Projection 493.14 s. Combined 558.89 s. Gate passed. Main N stayed 10.
- Pre-main count forecast: opening and bag-empty expected 15 positions, short of 20. Thresholds not changed.
- Main wall 477.459 s. Seeds 20261612–20261621. Overall mean −0.944, CI −1.673 to −0.326. Late harm. Opening 17 positions, underpowered. No adoption (D-033).
- Pytest of the three stage-margin test modules: 19 passed, exit 0. No engine change. No commit.

## 2026-10-14 (session 33 — EX-034)

- Offline diagnosis of the stored EX-033 primary rows. No new games.
- Agreement 100/233 (0.429). Disagreement mean −1.654, CI −3.086 to −0.571. Negative mass spread: worst 10% share 0.358, worst game 0.172.
- 68 overrides are not favored by stored score, leave, or exposure. 91% of harmful overrides score less. Exploratory filter mean +0.592 on the same 10 games. Not confirmed (D-034).
- Pytest `tests/test_ex034_override_diagnosis.py`: 7 passed, exit 0. EX-035 preregistered, not started. No commit.

## 2026-10-14 (session 34 — EX-035)

- Frozen score filter, seeds 20261640–20261649. Rule not refit. Wall 356.976 s. 0 invalid. 10 games, all playout.
- Filtered mean −0.112, CI −0.444 to 0.118. Leave-one-game-out crosses 0. Filter changed 85/232 moves. Unfiltered mean −0.922, CI includes 0. INCONCLUSIVE (D-035). No adoption. No match.
- Pytest `tests/test_ex035_score_filter.py`: 4 passed, exit 0. No engine change. No commit.

## 2026-10-16 (session 35 — landing copy)

- Rewrote the landing so it matches the local ENABLE opponent. Removed the post-game blunder review, the "full lexicon" line, and the claim that the bot will not bingo into a dead rack.
- Page titles and a few play/analyze status strings no longer use em dashes as asides.
- `python -m pytest tests/test_web_api.py::test_health_and_static tests/test_web_api.py::test_analyze_page_and_position -q --tb=line`. Exit 0. 2 passed. Browser not opened. No engine change. No commit.

## 2026-10-16 (session 36 — analyze field)

- Opponent score box on the analyze page overflowed the sidebar. Number inputs keep a ~220px minimum, so the right-hand field crossed a 380px sidebar by 89px at 1280px wide.
- Field inputs now fill their column and the score row can shrink. Headless Chrome: `#score-b` is 20px inside `.sidebar` at 1280, 1000, 860, 720, and 480. No engine change. No commit.
