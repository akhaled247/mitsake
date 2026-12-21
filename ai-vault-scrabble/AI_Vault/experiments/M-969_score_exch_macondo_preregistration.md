# M-969 — opt-in depth-2 inner-sim exchanges (`score_exch`) vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-12 **before** any M-969 match arm, helper call, or official-seed transition. **2026-12-12 isolation freeze:** candidate is worktree `C:\GitHub\scrabble-wt-m969-score-exch` at HEAD `cf6cd80f` plus **exactly three** score-exchange source files (`agents.py` allow-list, `search.rs` inner-ply exchanges, `ex043` CLI choice). Shared mixed checkout is **not** the panel tree. Champion defaults **unchanged**. Seeds **20299875–20299974** stay `RESERVED_NOT_INVOKED` until immediately before the first arm. See appendix.

**Class:** external strength **and** efficiency comparison of a **new opt-in** serial Rust depth-2 inner-eval, `depth2_inner_eval="score_exch"`, against pinned Macondo v0.13.9 `SIMMING_BOT`. **Not** a retune of closed M-968 12×8/5000 ms `inner_eval=score`. **Not** EX-206/207/208 inner-equity retune. **Not** search-root-exchanges. **No** champion promotion.

**Experiment ID:** `M-969` (exact-ID search of live route files found no prior M-969).

## Why this candidate

M-968 (same 12×8 `equity_score_union`, `reply_eval=max_score`, matched **5000 ms** ceilings) **FAIL**ed the joint court: pair-mean spread **4.315**, two-sided 95% CI **[-9.8567, +18.4867]**, one-sided 95% t LB **−7.5439** (need `d̄ ≥ +8` and LB `> 0`); wall geo **0.19058**, one-sided UB **0.20187** **PASS**. Seeds **20299775–20299874** stay `INVOKED_RETIRED`. Do **not** retune that package or reuse those seeds. M-967 is an integrity stop (no outcome inference).

Pinned Macondo v0.13.9 `turnplayer/utils.go` `GenBestStaticTurn` generates exchanges when `exchAllowed` (bag ≥ 7). `Simmer.simSingleIteration` uses `bestStaticTurn` for inner replies. Mitsake inner generators on the depth-2 court are **play-only**; exchanges appear only at root via `_exchange_if_strictly_better`. Gap: inner-ply leave-vs-play exchange eligibility.

**Question (frozen):** On the same host, lexicon, rules, **one worker each**, and matched **5000 ms** per-decision wall ceilings, is the opt-in candidate

serial Rust **depth-2** `equity_score_union` **12×8**, `depth2_inner_eval=score_exch`, `total_decision_deadline_ms=5000`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` with the corrected helper?

## Candidate package

| Knob | Frozen value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | **2** |
| `rollout_depth_ms_cap` | **5000** |
| `total_decision_deadline_ms` | **5000** (opt-in; **not** a default) |
| Candidates × trials | **12 × 8** |
| `candidate_pool` | `equity_score_union` |
| `depth2_inner_eval` | **`score_exch`** (new; max_score among placements; exchange if keep-leave **strictly** beats that play's static equity; bag ≥ 7) |
| `reply_eval` | `max_score` |
| `rollout_utility` | `legacy` |
| Allocator / rack | `uniform` / `uniform` |
| Exact endgame | on; tile threshold **6** |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Parallel / M752 / BAI / PEG / late-depth / bag-cycle | **off** |

Champion remains `champion-guarded-legacy-depth1` with `total_decision_deadline_ms=None` and `depth2_inner_eval="score"`.

## Isolated tree

**Panel worktree** `C:\GitHub\scrabble-wt-m969-score-exch` (HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958`). Engine candidate tracked delta vs HEAD is **exactly**:

- `mitsake/scrabble_engine/agents.py` (add `score_exch` to the constructor allow-list; default remains `"score"`)
- `mitsake/scrabble_native/src/search.rs` (`INNER_EXCHANGES_ENABLED` default false; inner-ply exchange when keep-leave strictly beats max_score play equity and bag ≥ 7)
- `mitsake/scripts/ex043_macondo_panel.py` (`--search-depth2-inner-eval` choice `score_exch`)

Engine-diff SHA-256 of that three-file `git diff HEAD`: `19edfdbcfd3983a799ea327a49dfc05f254a4d7d2eb646ef91eaaa135b5658c9`.

Harness overlay (not the score_exch mechanism; required so `merge_external_scores` keeps BestPlay/helper/CPU keys, M-965 stop): M-967 copies of `run_bench_external.py`, `test_bench_external.py`, `macondo_client.py`, `test_macondo_bestplay_wall.py`, plus worktree `m962_outcome_blind_panel.py` that loads compiled native from `mitsake/isolated_native_site` via `MITSAKE_ISOLATED_NATIVE_SITE`.

Compiled native: `maturin build --release` with `CARGO_TARGET_DIR=...\target-m969iso`; wheel extracted to `C:\GitHub\scrabble-wt-m969-score-exch\mitsake\isolated_native_site`. Shared `C:\GitHub\scrabble\mitsake\.venv` is **not** installed into or mutated. Interpreter remains `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe` for third-party imports only. Do **not** set `MITSAKE_PANEL_ALLOW_LIVE_HEAD`. Do **not** use the shared mixed checkout or `C:\GitHub\scrabble-wt-m967-depth2-deadline`.

## Opponent pin

Re-hash immediately before invocation; mismatch stops without invoking seeds.

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`SIMMING_BOT`) |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` SHA-256 `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` |
| Helper (corrected) | `.tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` |
| Do **not** use | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` SHA-256 `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` |
| Go module | `github.com/domino14/macondo` v0.13.9 `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| NWL23.kwg | SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| SIM threads | **1** |
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=5.0` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (**infrastructure only**; **not** thinking time) |

Do **not** open M-963/M-964/M-967 helper traces for play/score fields. Do **not** reopen M-965 artifacts for outcomes. Do **not** retune M-968/M-966.

## Matching and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge. One search worker each.

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=5.0`
- Mitsake: `--search-total-decision-deadline-ms 5000`, `--search-rollout-depth-ms-cap 5000`, `--search-depth2-inner-eval score_exch`
- Watchdog: `MACONDO_CGP_BOT_TIMEOUT_SIM=600` is **not** thinking time.

Actual thinking time: `full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` (`bestplay_elapsed_ns`). Do **not** clip BestPlay elapsed. `--search-warmup-native` required. No `--turn-jsonl-out`.

## Seeds

- **100** clusters, **200** adjacent seat-swap games. Sample size chosen **before** any M-969 outcomes.
- Block **20299875–20299974** inclusive.
- `--base-seed 20299875 --games 200 --seat-swap-pairs`
- Games `2k` and `2k+1` share seed `20299875+k`.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-12):** lifecycle table has **no** row for this block. Word-boundary search of vault md/json/jsonl/py for `20299875–20299974` hits **only** the next-unused pointer in TASK/AGENT_CURRENT/RESEARCH_LOG/M-968 closeouts (ignored as pointer, not consumption). No JSON seed-field collision on this block. Unopened helper traces (`M-963`/`M-964`/`M-967` jsonl) were **not** opened.
- Registry row **`RESERVED_NOT_INVOKED`**. Set **`INVOKED_RETIRED` immediately before** the first match arm. Never roll back.
- Never reuse M-968 `20299775–20299874`, M-967 `20299675–20299774`, M-966 `20299575–20299674`, M-965 `20299475–20299574`, M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`.

## Integrity

Stop immediately, retire the whole block, and **do not** analyze outcomes if any of:

1. Native `.pyd` / helper / Macondo / KWG / KLV2 mismatch vs freeze; `.pyd` loaded from shared `mitsake/.venv`; M-963 helper used; missing `score_exch` source on the isolated worktree; panel run from shared mixed checkout.
2. Wrong opponent/BotCode/workers/lexicon; missing `--search-rollout-depth 2`, `--search-depth2-inner-eval score_exch`, or `--search-total-decision-deadline-ms 5000`; candidates≠12; trials≠8; pool≠`equity_score_union`; Macondo env timeout ≠ `5.0`.
3. Constructor `ValueError`.
4. Fewer than 200 complete legal games or 100 pairs; illegal move; helper timeout; missing JSON/trace; seed ≠ `20299875 + game_index // 2`.
5. Missing/nonfinite wall/CPU; `games_detail` missing required BestPlay/context/helper/CPU keys; `context_error` not in `{ "", "context deadline exceeded" }`; helper returncode ≠ 0; helper-trace count ≠ Macondo decisions.
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s sum of actual engine decision walls > **36000** s.
7. Interim peek of spreads/ratios; replacement games; writing into M-962…M-968 result/trace paths.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Same estimators and hurdles as M-966 / M-968 (unchanged; **not** revised after M-968 FAIL):

**Strength:** pair mean `d̄` (n=100); `d̄ ≥ +8` **and** one-sided 95% Student-t LB `> 0`.

**Efficiency (wall):** geometric mean of pair ratios of actual whole-game engine decision walls; one-sided 95% UB **< 1.00**.

**Secondary CPU:** cannot pass efficiency.

Both co-primaries required. Deadline overrun is reported, not an efficiency pass by itself.

This cycle **does not** inspect strength outcomes. Outcome-blind integrity audit is a **later, non-concurrent** Cursor session. Strength analysis is a **separate one-shot** only if that audit passes.

## Decision rule

| Result | Action |
| --- | --- |
| Hash mismatch vs freeze | Do not start. Block stays `RESERVED_NOT_INVOKED` unless an arm was already marked `INVOKED_RETIRED`. |
| Both hurdles pass, integrity complete | Measured rung clear of **this opt-in `score_exch` package** vs this SIMMING pin. **Do not** change champion defaults. Milestone commit only after route-required correctness. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **FAIL** or **INCONCLUSIVE** as registered. No retune on these seeds. No milestone commit. LOOP **ACTIVE**. |
| Integrity stop | Retire the block. No outcome inference. |

## Authorized launch

After freeze-path re-hash **MATCH** and seed row `INVOKED_RETIRED`, invoke **once** the hidden `Start-Process` in `M-969_launch.ps1`. No retries.

## Artifacts

| Path | Role |
| --- | --- |
| `experiments/M-969_score_exch_macondo_preregistration.md` | this freeze |
| `experiments/M-969_candidate_freeze_manifest.json` | hashes |
| `experiments/M-969_launch.ps1` | detached launcher |
| `docs/plan/benchmark-seeds.md` | **20299875–20299974** lifecycle |
| `experiments/M-969_results.json` | after complete panel only |
| `experiments/M-969_helper_trace.jsonl` | helper IPC (not BestPlay wall) |
| `experiments/M-969_panel_stdout.log` / `_stderr.log` | child stdio |
| `experiments/M-969_process_status.json` | exit/UTC/exists booleans |
| `experiments/M-969_integrity_audit.json` | later outcome-blind audit |
| `experiments/M-969_analysis.md` / `.json` | later one-shot analysis after integrity pass |

No NASPA. No NWL23 cloud transfer. GPL Macondo/MAGPIE are behavioral references only; no source copied.

## Appendix — 2026-12-12 isolation freeze (pre-invocation)

Shared mixed checkout remains dirty and is **not** used for the panel. Isolated worktree `C:\GitHub\scrabble-wt-m969-score-exch` HEAD `cf6cd80f`. Engine tracked delta vs HEAD is the three score-exchange files only (diff SHA-256 `19edfdbcfd3983a799ea327a49dfc05f254a4d7d2eb646ef91eaaa135b5658c9`). Champion `SearchAgent` defaults unchanged (`rollout_depth=1`, `depth2_inner_eval="score"`, `total_decision_deadline_ms=None`).

Correctness (CONSTRAINTS pre-existing baseline-failure exception allowed): focused `cargo test inner_exchange` **3/3**; focused `test_m969_score_exch_inner.py` **3/3**; wrapper tests `test_m962_outcome_blind_panel.py` **25 passed** on this freeze; prior isolated-candidate full pytest with `CARGO_TARGET_DIR=...\target-m969iso` **1707 passed, 3 skipped, 2 failed** (`test_m943` / `test_m944` `-64.0 != -38.8`); frozen HEAD worktree replay of those two nodes reproduces both; candidate `test_rust_engine_smoke.py` with dedicated target **2/2**. Shared `.venv` `.pyd` remains `ed46b73caa0e1a33d1370feb86e6f34d3afa5c8454e0cc77b928b468f089db6c` (unchanged by this freeze). Isolated `.pyd` SHA-256 `71751729ff53b61395cc61834b2836ec82047fd894a3a9ba45c4c8ce4b7636dc`.

Do **not** inspect M-969 strength outcomes in the launch session. Outcome-blind integrity audit is a later non-concurrent session.

## Appendix — Integrity stop (2026-12-12)

This appendix records an **INTEGRITY STOP**. It does **not** change the frozen M-969 question, gates, analysis estimators, or seed identities. **NO STRENGTH ANALYSIS.** **NO INFERENCE** of spreads, win rates, wall ratios, CPU ratios, or means. **Do not retry. Do not reuse 20299875–20299974.** `M-969_results.json` was never written. Helper-trace play/stdout payloads were **not** opened for this closeout.

**Exact failure (integrity/process/logs only):** panel child `panel_exit_code=1`. UTC `2026-12-12T12:57:46Z`–`2026-12-12T12:59:00Z` (**74** s; under 57600 s cap). Stdout empty (**0/200** progress lines). After the first game row returned, worktree wrapper `m962_outcome_blind_panel.py:150` raised `M962IntegrityError: Macondo context_error is not empty at decision 0`. Helper trace **12** records; all `returncode=0`; `timed_out=false`; `cpu_limit_fired=false`; executable `macondo-cgp-bot-v0.13.9-context-bound-m964.exe`. Exact `context_error` string remains **unobserved** (JSONL stores `stdout_sha256` only). Isolated worktree HEAD `cf6cd80f`, three-file engine diff SHA-256 `19edfdbcfd3983a799ea327a49dfc05f254a4d7d2eb646ef91eaaa135b5658c9`, isolated `.pyd` `71751729ff53b61395cc61834b2836ec82047fd894a3a9ba45c4c8ce4b7636dc`, freeze/pins **MATCH**. Prereg Integrity items **4** and **5** fail. Not a Python communicate/watchdog timeout. Not a constructor `ValueError`. Same wrapper-empty-`context_error` class as **M-963**.

| Artifact | Role |
| --- | --- |
| `experiments/M-969_integrity_audit.json` | SHA-256 `6ab7978dab00df795cc1682f0660fa05b833880f77956b88969b5f40bfaede54`; overall **fail**; `strength_analysis=prohibited` |
| `experiments/M-969_process_status.json` | exit **1**; `results_json_exists=false` |
| `experiments/M-969_panel_stdout.log` | empty |
| `experiments/M-969_panel_stderr.log` | wrapper `M962IntegrityError` traceback |
| `experiments/M-969_helper_trace.jsonl` | **12** records; **retain**; play/score fields **not inspected** this closeout |
| `experiments/M-969_results.json` | **absent** |
| `experiments/M-969_launch.ps1` | SHA-256 `482e04fcaee0c8a3d91287fb7d96e61e84cb978417703398ff4198eeb5d73dd8` |
| `experiments/M-969_candidate_freeze_manifest.json` | SHA-256 `e90b52258d572d06c44c6c11dca6097618e60f7a07e04bebd3e685b33136873c` |

No retry, no tests this closeout, no engine edit, no champion-default change, no commit. Next unused official seed **20299975**. **No candidate selected.**
