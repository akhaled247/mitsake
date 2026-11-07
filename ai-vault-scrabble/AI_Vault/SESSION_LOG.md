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

## 2026-11-04 (session 154 — EX-262 disposition)

- EX-262 treatment confirm: −26.35 (95% CI −71.74..+19.04), score rate .30, 6–14; matched control: +16.25 (−30.06..+62.56), .60, 12–8. Treatment-control −42.60 (approx. Welch CI −109.6..+24.4), inconclusive, no promotion or adoption.
- Treatment mean search time was 7,074.7ms/decision versus 5,494.4ms control; compute match failed. All confirms replayed; live/replay mean absolute divergence was 73.00 and 65.05 points/game.
- Retired conditional guardrail seeds `20265481–20265485`; next fresh seed `20265486`. Updated EX-262 results, seed ledger, todo, plan, AGENT_CURRENT, and ladder state. Open M-280 for live move/reply telemetry. No tests or engine changes this session; no commit.
## 2026-11-04 (session 155 — EX-264 actual reply exposure)

- EX-264 completed all 20 live games in 3,570.2s with no truncations. Mean spread −18.8 (95% CI −54.54..+16.94), score rate .35, 7–13; observational only.
- Validated all 516 live turn events: no continuity, seat, score-delta, board-shape, or final-score errors; no hidden tile identities. 251 actual replies averaged 32.77; 33 scored ≥70, and 69 crossed the search-side lead.
- Replayed all 20 seeds (500 turns). Move agreement 23.6%; matched-turn spread MAE 29.00; final spread MAE 51.45; sign mismatches 5/20. Replay is diagnostic only.
- Wrote EX-264 results and registered EX-265 fresh blocks `20265511–20265565`; next seed `20265566`. M-282 surveys a distinct counterplay mechanism and preregisters EX-265 under the post-EX-239 6,000ms/8h/2h/4h exploration policy. Formal promotion remains frozen on EX-182.
- Focused EX-263 telemetry tests had passed 7/7 earlier. No tests ran alongside the panel/replay; no code changed in this disposition slice; no commit.

## 2026-11-04 (session 156 — EX-265 disposition and EX-266 Gumbel route)

- EX-265 treatment/control screens and 20-game exploration confirms all completed without truncation. Treatment confirm −27.50 (95% CI −80.18..+25.18), control −7.45 (−46.29..+31.39); treatment-control −20.05 (approx. −85.50..+45.40). Ambiguous; rung 13 remains blocked.
- Confirm panel wall was 9,205.4 seconds combined, under the paired four-hour cap. Replays completed all 50 games; lead-flip extension counts were 8,418 in treatment screen and 20,946 in treatment confirm, zero in controls. Replay divergence was material and recorded as diagnostic only.
- Wrote EX-265 results and closed M-282. No conditional hasty guardrail; its registered block remains unused under the preregistered substantive-evidence gate.
- Surveyed Gumbel-Top-k root policy improvement in M-283; indexed the ICLR 2022 primary source as R-49. Registered EX-266 blocks `20265566–20265620` before preregistration/code; preregistered shared-Gumbel root selection in EX-266. Next seed `20265621`.
- Updated todo, plan, AGENT_CURRENT, S4 ladder state, seed ledger, and checkpoint. M-284 is active. EX-266 pre-change pytest/build/code work remains to be done. No commit.

## 2026-11-04 (session 157 ? EX-266 crushed screen and next survey)

- Closed EX-266 from live panel JSON/results: treatment ?62.4 (95% CI ?165.24..+40.44; score rate .40), crushed; control ?7.8 (?149.26..+133.66). No confirms or guardrail; rung 13 remains blocked.
- Reconciled the seed ledger: EX-266 screens consumed, conditional blocks `20265576?20265620` reserved; corrected the inaccurate sequential-halving label to uniform per-root allocation.
- Updated todo, plan, AGENT_CURRENT, and S4 ladder routing. M-285 is active; next fresh seed is `20265621`. No commit.

## 2026-11-04 (session 157 continued - EX-267 registered)

- Surveyed anytime Monte Carlo and particle cascade; recorded why their full algorithms do not transfer directly to Mitsake single-process rack inference.
- Registered EX-267 fresh seeds `20265621-20265675` before preregistration/code; preregistered independent EX-259 replication with hard combined 6,000ms deadline.
- M-286 active: implement, validate, run serial panels/replays under the 8h/2h/4h post-EX-239 caps. Formal promotion remains EX-182 only.
## 2026-11-04 (session 159 — EX-268 deadline gate failure and EX-269 reserve)

- Implemented EX-268 cooperative cancellation in Rust GADDAG root/reply traversal, separate treatment opt-in, diagnostic counters, and replay metadata. Release build succeeded; focused native tests 4/4, focused Python tests 25/25, full pytest 502 passed / 1 existing skip.
- EX-268 treatment screen: +40.2 (95% CI -24.21..+104.61), 3-2; 6/55 decisions >100ms late (10.9%), p99 6155ms, max overrun 155.1ms. Deadline gate failed; screen was not crushed.
- Cooperative no-reserve control: -6.2 (95% CI -173.04..+160.64), 2-3; 37/62 decisions >100ms late (59.7%), p99 21193ms, max overrun 15192.9ms. Treatment-control estimate +46.4 (approx. CI -132.4..+225.2) is compute-mismatched and diagnostic only.
- Replayed all ten games. Treatment: 115 turns, 20.4% normalized move agreement on 54 aligned search decisions, spread MAE 31.0. Control: 113 turns, 12.5% agreement on 56 search decisions, MAE 87.3. Wrote [EX-268 results](experiments/EX-268_cooperative_deadline_movegen_results.md); no confirms/guardrail, conditional seeds retired.
- The first treatment launch failed before a game due to a Python keyword mismatch; its seed block `20265676-20265680` was consumed under the preregistered any-start rule. Replacement `20265731-20265735` was registered before retry.
- Surveyed Stockfish's soft optimum / hard maximum time management, mechanism and attribution only. Registered EX-269 blocks `20265736-20265790` and preregistered a 250ms finalization reserve under the same 6,000ms end-to-end deadline. M-291 active; next seed `20265791`.
- Updated todo, plan, AGENT_CURRENT, S4 ladder state, seed ledger, and checkpoint. No rung advancement or champion change. No commit.

## 2026-11-04 (session 160 — EX-269 treatment crushed; timing gate passes)

- EX-269 treatment screen `20265736-20265740`: mean −73.4 (95% CI −96.41..−50.39), score rate 0.00, 0-5. Crushed by both strength screen gates.
- Its 250ms reserve passed the deadline gate: 0/52 decisions >100ms late, p99 6089.8ms. Control screen `20265741-20265745`: +43.6 (95% CI −44.83..+132.03), score rate .60, 3-2; 3/61 >100ms late, p99 6116.3ms. Difference −117.0 (approx. independent-normal 95% CI −208.3..−25.7) is unpaired small-screen diagnostic only.
- Search compute averaged 5177.9ms/decision treatment and 5172.3ms control. Cap hits were 40/52 and 46/61. All five games per arm completed.
- Replayed all ten completed games. Treatment: 110 turns, 105 common live/replay keys, 16/52 exact aligned search moves, MAE 37.85. Control: 121 turns, 116 common keys, 22/57 exact moves, MAE 33.79. Loss traces contain repeated high-scoring opponent seven-letter plays; replay remains nondeterministic under wall-clock caps.
- Retired conditional confirms `20265746-20265785` and guardrail `20265786-20265790` unused. Next fresh seed `20265791`. M-292 active to survey and preregister a distinct integrated EX-270 package using the post-EX-239 exploration tools; do not retune EX-269 reserve.
- Wrote [EX-269 results](experiments/EX-269_soft_hard_deadline_reserve_results.md) and [session160 checkpoint](session_checkpoints/2026-11-04-session160-ex269-crushed-ex270-route.md); updated todo, plan, seed ledger, AGENT_CURRENT, and S4 ladder state. No rung advancement, champion change, or commit.


## 2026-11-05 (session 162 ? EX-270 crushed; compute gate failed)

- Implemented combined four-worker parallel rollouts and exact candidate-board bingo strata at 64 trials/candidate. Added Rust coverage for 64-trial 32/32 allocation, zero/one-mass support, stable result reduction, lazy capped fallback, and tiny-bag exact weighting; added a Python/Rust combined-court integration test.
- Pre-change pytest: 503 passed, 1 skipped. Native Rust bingo tests: 3 passed. Release extension built. Post-change pytest: 504 passed, 1 skipped in 422.36s.
- Treatment screen `20265791-20265795`: mean ?58.4 (95% CI ?141.24..+24.44), score rate .20, 1?4; crushed. Uniform control on the same seeds: ?108.8 (95% CI ?227.68..+10.08), rate .20, 1?4. Paired delta +50.4 (95% CI ?133.32..+234.12), diagnostic only.
- Timing/compute gate failed: treatment mean search 7,441.9ms/decision vs 2,895.1ms control; p99 15,194.7ms; 39/60 decisions >100ms late. Treatment had 55/60 cap hits, 2,560 completed parallel jobs, 62,848 depth-1 fallbacks, and 55 movegen interruptions. Control had 7/60 cap hits and 60,005 completed jobs.
- Replayed all ten games. Treatment replay MAD was 70.0 points/game with 2/5 sign disagreements; control MAD 36.8 with 1/5. Actual panel traces remain the source for loss patterns.
- Wrote [EX-270 results](experiments/EX-270_parallel_board_bingo_results.md) and [session162 checkpoint](session_checkpoints/2026-11-05-session162-ex270-crushed.md); retired conditional confirm `20265801-20265820` and guardrail `20265821-20265825` unused. Next fresh seed `20265826`.
- M-293 closed; M-294 active to survey a distinct external mechanism and preregister the next package under the post-EX-239 policy. Rung 13 remains blocked; no champion change, advancement, or commit.

## 2026-11-05 (session 164 — EX-271 crushed; M-296 routed)

- Implemented the EX-271 rack-point control variate in Rust with panel/replay wiring and per-decision/per-panel variance and covariance telemetry. Release build succeeded; exact tiny-bag expectation/unbiasedness plus synthetic variance tests passed. Focused panel/replay integration checks: 26 passed; full post-change pytest: 505 passed, 1 skipped.
- Paired treatment/control screens on seeds `20265826-20265830` completed serially. Treatment mean −46.4 (95% CI −102.82..+10.02; score rate .20), crushed. Control mean +7.4 (95% CI −63.82..+78.62; score rate .40). Paired delta −53.8 (95% CI −151.81..+44.21).
- Treatment mean search compute 2,580.6ms/decision vs control 2,169.7ms (+18.9%, outside ±5% gate). Treatment variance ratio 1.0323 (raw 677.043; adjusted 698.894; covariance +2.415). No confirm or guardrail eligible.
- Replayed all ten games. Replay mean absolute spread divergence: 30.2 treatment, 70.2 control. Losses retained recurring opponent bingo sequences. See [EX-271 results](experiments/EX-271_rack_point_control_variate_results.md).
- Retired conditional confirms `20265831-20265850` and hasty guardrail `20265851-20265855` unused; next fresh seed `20265856`. M-295 closed; M-296 active to survey and preregister a distinct package. Rung 13 remains blocked; promotion stays frozen on EX-182. No champion change or commit.


## 2026-11-05 (session 163 ? EX-271 preregistered)

- Closed EX-270: treatment ?58.4 (95% CI ?141.24..+24.44; rate .20), crushed; control ?108.8 (95% CI ?227.68..+10.08). Treatment failed timing/compute: mean search 7,441.9ms vs 2,895.1ms, 39/60 decisions >100ms late. All ten games replayed; conditional seeds retired unused.
- Surveyed Monte Carlo control variates in Veness et al. (NeurIPS 2011) and Scrabble point-differential simulation in Heuri/Quackle.
- Registered EX-271 paired screen seeds `20265826-20265830`, conditional paired confirm `20265831-20265850`, and guardrail `20265851-20265855` before preregistration or code.
- Preregistered fixed-coefficient, exact-mean opponent-rack face-point control variate on the same uniform four-worker 64-trial court. No additional move generation or samples. See [M-294 survey](experiments/M-294_control_variate_survey.md) and [EX-271 preregistration](experiments/EX-271_rack_point_control_variate_preregistration.md).
- M-294 closed; M-295 active. Next fresh seed after EX-271 reservations: `20265856`. Rung 13 remains blocked; promotion stays frozen on EX-182. No code changed in this slice; no commit.

## 2026-11-05 (session 165 — EX-272 preregistered)

- Completed M-296 survey of WU-UCT parallel root allocation and registered paired screens 20265856-20265860, conditional confirms 20265861-20265880, and guardrail 20265881-20265885 before preregistration or code.
- Preregistered EX-272: dynamic four-worker candidate allocation with completed and in-flight counts; 8 initial visits/candidate, 768 total jobs, 128 maximum/candidate, fixed beta 26. Matched control uses 64/candidate and the same pre-sampled pools. See [M-296 survey](experiments/M-296_unobserved_parallel_root_survey.md) and [EX-272 preregistration](experiments/EX-272_wu_uct_parallel_root_preregistration.md).
- M-296 closed; M-297 active. Next fresh seed 20265886. Rung 13 remains blocked; promotion remains frozen on EX-182. No code changed in this slice; no commit.


## 2026-11-05 (session 166 ? EX-272 early stop; M-298 routed)

- EX-272 initial screens were invalid for matched compute: `equity_score_union` returned more than 12 roots. WU-UCT completed 46,080 jobs, fixed control 63,859; mean compute differed by 37.4%, and control had 3/58 decisions >100ms late. Initial means (?34.6 treatment, +18.2 control) are diagnostic only. Replayed all ten games.
- Registered replacement seeds `20265886-20265890` and conditional blocks before correcting code. Capped both parallel root policies at exactly 12 roots; focused tests (including exact 768-job accounting), Rust scheduler unit, release build, and full pytest passed (507 passed, 1 skipped).
- Corrected WU-UCT treatment lost three games (?171, ?16, ?64; partial mean ?83.7, 0?3), then began seed `20265889` and wrote six incomplete turns. Stopped under the exploration early-stop allowance. No five-game classification, paired control, confirm, guardrail, or promotion. Retired conditional blocks; next fresh seed `20265916`.
- Wrote [EX-272 results](experiments/EX-272_wu_uct_parallel_root_results.md) and [session166 checkpoint](session_checkpoints/2026-11-05-session166-ex272-early-stop-next-survey.md). M-297 closed; M-298 active to survey a distinct mechanism under the expanded exploration policy. Rung 13 remains blocked; promotion remains frozen on EX-182. No champion change or commit.

## 2026-11-05 (session 167 — M-298 data audit closed; M-299 routed)

- Audited M-207 and EX-263/264 artifacts: only five overlapping candidate-data seed groups, no independent teacher values, and insufficient grouped volume for train/validation/test. No forbidden hidden fields were found in the selected inputs.
- Added the deterministic `rl_data_audit.py` inventory and integrity tests; full pytest passed (510 passed, 1 skipped in 415.20s). No model or strength panel was run.
- Closed M-298 and routed M-299 to a bounded public-state teacher-ranked data pilot. Registered collection-only seeds `20265916-20265920`; they are not held-out evaluation or promotion seeds. Freeze labels, schema, teacher budget, and leakage checks before collection.
- Rung 13 remains blocked; the post-EX-239 exploration policy and frozen EX-182 promotion court remain in effect. See [session167 checkpoint](session_checkpoints/2026-11-05-session167-m298-data-audit-m299-route.md). No commit.

## 2026-11-05 (session 169 — M-300 corpus collected; M-301 holdout replacement registered)

- Collected all 35 M-300 games in eight serial batches: training 19, validation 8, test 8. All completed in 6,621.782s total; all batch hashes and row validations passed, zero hidden-field leaks, and no teacher decision exceeded 6,000ms.
- Aggregate audit accidentally read label and latency counts from the reserved test split `20265948-20265955` before model/config freeze. No model was trained or selected using these values. Retire those seeds from all model use and disclose the deviation in [M-300 results](experiments/M-300_teacher_data_corpus_results.md).
- Registered replacement test seeds `20265956-20265963` before [M-301 preregistration](experiments/M-301_teacher_test_replacement_preregistration.md). Keep replacement outputs sealed until the full model/evaluation pipeline is frozen. Next fresh seed: `20265964`.
- Updated tasks, plan, S4 ladder state, AGENT_CURRENT, and seed registry. Rung 13 remains blocked; official promotion remains frozen on EX-182. No code changes and no commit.
- See [session169 checkpoint](session_checkpoints/2026-11-05-session169-m300-corpus-holdout-deviation.md).

## 2026-11-05 (session 170 — M-301 replacement test collected and sealed)

- M-300 collected all 35 registered games in eight complete batches (6,621.782s total) with schema/parity checks, matching hashes, and zero hidden-field paths.
- Disclosed holdout deviation: M-300 test seeds `20265948-20265955` were included in aggregate label/latency audit before model freeze. No model training or selection used them; they are permanently retired from all model use.
- Collected replacement seeds `20265956-20265963` in two complete batches (8 games, 96 decision records; 1,205.583s). Only completion metadata and hashes were reviewed; JSONL content remains sealed. Next fresh seed `20265964`.
- M-302 is active to preregister offline ranker evaluation. For later strength trials, use the approved post-EX-239 integrated exploration policy while keeping formal promotion frozen on EX-182.
- Updated routing and state files. No code changes, no pytest during Macondo collection, no commit. See [session170 checkpoint](session_checkpoints/2026-11-05-session170-m301-test-sealed.md).
# Session 171 — M-303 transformer feasibility review (2026-11-05)

Verified EX-239's ambiguous confirm and M-302's validation no-go. Corrected stale M-302 routing in `AGENT_CURRENT.md` and the `tasks/plan.md` operational snapshot. Surveyed the 2026 Macondo transformer report and confirmed that EX-214 already tested Stop99-lite wide-root allocation. Recorded the clean-room transformer data/runtime feasibility limits in `experiments/M-303_transformer_evaluator_feasibility.md` and checkpoint `session171-m303-transformer-feasibility.md`. M-301 replacement test remains sealed. No code, panel, or tests run; M-303 remains active.

# Session 172 — EX-275 disposition and EX-276 implementation (2026-11-06)

Closed EX-275 as ambiguous: replacement-confirm treatment -5.70 (95% CI [-58.98, +47.58]), control -35.35 ([-89.80, +19.10]), paired +29.65 ([-25.21, +84.51]); treatment compute was 12.85% higher, failing its ±5% match gate. Replayed every completed screen, confirm, and guardrail game; move agreement was low, so replays remain forensic only. Wrote [EX-275 results](experiments/EX-275_empirical_win_rate_results.md), retired no additional seeds, and left the objective default-off. Reconciled M-304 / EX-274 as closed no-go because its result artifacts showed a crushed screen and failed root-generation speed gate.

Surveyed a coherent combination of candidate-board bingo rack stratification and direct empirical WDL using Heuri's board-conditioned bingo mechanism and Go Monte Carlo outcome selection as mechanism sources. Registered fresh EX-276 blocks `20266079-20266083`, `20266084-20266103`, and `20266104-20266108` before preregistration and code. Implemented exact hypergeometric post-stratification of WDL, draw=0.5, mean-spread tie break, and supported-stratum fallback. Rust focused tests passed 3/3; release build succeeded; focused Python tests passed 6/6. One test initially expected the wrong existing error text; corrected the assertion and reran successfully. No full pytest was run under the post-EX-239 policy. Rung 13 remains blocked; the paired EX-276 screen is next. See [session172 checkpoint](session_checkpoints/2026-11-06-session172-ex275-ex276-implementation.md). No commit.


# Session 173 — EX-276 paired screen disposition (2026-11-06)

Completed treatment and control screens serially, each under the two-hour wall cap, and replayed all ten games. Treatment was not crushed but failed the preregistered ±5% compute-match gate: treatment +35.4 (95% CI [-57.05, +127.85]), control -17.2 ([-46.43, +12.03]), paired +52.6 ([-80.86, +186.06]); treatment used 73.90% more search time per decision. No confirm or guardrail ran, and conditional blocks `20266084-20266108` were retired. Replay exact move agreement was 34/56 treatment and 28/57 control common moves. Wrote [EX-276 results](experiments/EX-276_bingo_aware_empirical_win_results.md), updated seed/task/plan/ladder routing, and opened M-308 for the next distinct mechanism. Rung 13 remains blocked; formal promotion stays frozen on EX-182. No quality floor was weakened and no commit was made. See [session173 checkpoint](session_checkpoints/2026-11-06-session173-ex276-screen-disposition.md).

# Session 174 — EX-277 paired screen disposition (2026-11-06)

Applied the owner-approved post-EX-239 exploration policy: EX-277 used a paired treatment/control 5-game screen, the 6,000ms per-decision allowance, focused validation, release build, and full screen replays. The move-stability treatment averaged +9.0 (95% CI [-64.41, +82.41]); flat control averaged +59.8 ([-24.01, +143.61]); paired mean -50.8 (95% paired CI [-193.33, +91.73]). Treatment measured 4,374.144ms/search decision versus control 6,015.112ms (-27.28%), so the preregistered +/-5% compute gate failed. No confirm or guardrail ran; conditional seeds `20266114-20266138` were retired. Replayed all ten games; exact live/replay move agreement was 33/59 treatment and 17/58 control. Wrote [EX-277 results](experiments/EX-277_move_instability_clock_results.md), updated seed/task/plan/ladder/routing state, and opened M-309 for the next integrated package survey. Rung 13 remains blocked and formal promotion remains frozen on EX-182. Focused Rust/Python checks and release build passed; no quality floor was weakened and no commit was made. See [session174 checkpoint](session_checkpoints/2026-11-06-session174-ex277-screen-disposition.md).
