# M-967 — opt-in serial depth-2 + 2500 ms total-decision deadline vs Macondo v0.13.9 SIMMING

**Status:** **INTEGRITY STOP / NO STRENGTH INFERENCE** (2026-12-12). Official block **20299675–20299774** is `INVOKED_RETIRED` **permanently**. Outcome-blind audit `M-967_integrity_audit.json` overall **fail**. **No** `M-967_results.json`. After **144/200** outcome-blind progress lines, Macondo helper trace record **1808** returned **2**; `context deadline exceeded` led to Macondo v0.13.9 `endGameBest` panic at `elite.go:166`. **No strength analysis, retry, result, or commit.** Never reuse this block. See appendix **Integrity stop**. Live next route is **M-968** (**pending authorization**; not launched). Champion defaults **unchanged**.

**Class:** external strength **and** efficiency comparison of a **distinct** opt-in candidate against pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected M-964 helper** and the **M-966 telemetry-persistence harness**. Not champion defaults. Not a retune of closed M-966 depth-1 deadline. **No** champion promotion.

**Experiment ID:** `M-967` (exact-ID search of live route files found no prior M-967).

## Why this candidate (source gap; not a closed knob)

M-966 measured `champion-guarded-legacy-depth1` + `total_decision_deadline_ms=2500` and **FAIL**ed strength (mean pair spread **−393.4**, 95% CI **[−406.92, −379.88]**). Do **not** retune that depth-1 package or reuse **20299575–20299674**.

Pinned Macondo v0.13.9 `ai/bot/elite.go` SIMMING is Monte Carlo with opponent-reply plies (`simPliesFor` / `Simmer`), not one-ply static search. Mitsake’s existing **serial depth-2** court (`rollout_depth=2`, `reply_eval=max_score` ≈ Macondo `bestStaticTurn` replies) is the established-method analogue. `SearchAgent` already requires `total_decision_deadline_ms` **only** with `rollout_depth=2` (HEAD `cf6cd80f`; `agents.py`). M-962 never measured that contract: it passed the deadline on champion depth-1 and stopped before game 1. M776 measured a **16-worker M752** package, not this 1-worker matched-ceiling court. EX-283–286 closed **wider** root support (24 vs 12), not 12×8 serial depth-2.

**Question (frozen):** On the same host, lexicon, rules, **one worker each**, and matched **2500 ms** per-decision wall ceilings, is the opt-in candidate

serial Rust **depth-2** `equity_score_union` **12×8**, `total_decision_deadline_ms=2500`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` with the corrected helper?

## Candidate package

| Knob | Frozen value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | **2** |
| `rollout_depth_ms_cap` | **2500** |
| `total_decision_deadline_ms` | **2500** (opt-in; **not** a default) |
| Candidates × trials | **12 × 8** |
| `candidate_pool` | `equity_score_union` |
| `reply_eval` | `max_score` |
| `rollout_utility` | `legacy` |
| Allocator / rack | `uniform` / `uniform` |
| Exact endgame | on; tile threshold **6** |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Parallel / M752 / BAI / PEG / late-depth / bag-cycle | **off** |

Champion remains `champion-guarded-legacy-depth1` with `total_decision_deadline_ms=None`.

## Isolated tree

Worktree `C:\GitHub\scrabble-wt-m967-depth2-deadline` at detached **`cf6cd80f7ba9545256b1a399a4bfde6c51121958`**. Engine native source is that HEAD (depth-2 deadline contract). **Do not** copy M-963 depth-1 deadline `agents.py`.

**Authorized harness-only overlays** (from the already-measured M-964/M-966 helper+telemetry path; not search policy):

- `mitsake/scripts/run_bench_external.py` + focused merge test (wrapper telemetry whitelist)
- `mitsake/scripts/m962_outcome_blind_panel.py` + focused wrapper tests
- `mitsake/scrabble_engine/macondo_client.py` + `tests/test_macondo_bestplay_wall.py` (fractional 2.5 s / allowed `context deadline exceeded`)
- `mitsake/tests/test_m967_depth2_deadline_package.py` (constructor freeze)

Interpreter: `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`. `PYTHONPATH` = worktree `mitsake`. Build native in the worktree with that venv (`VIRTUAL_ENV` + `PYO3_PYTHON`). Record loaded `.pyd` SHA-256 before the first game.

## Opponent pin

Same as M-966. Re-hash immediately before invocation; mismatch stops without invoking seeds.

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
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (not thinking time) |

Stage A reuse: `M-964_seedless_helper_diagnostic.json` SHA-256 `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7` **only** while helper/source hashes still match. Do **not** re-run Stage A. Do **not** open M-963/M-964 traces. Do **not** reopen M-965/M-966 artifacts for outcomes (M-966 analysis already closed).

## Matching and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge. One search worker each.

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`
- Mitsake: `--search-total-decision-deadline-ms 2500` and `--search-rollout-depth-ms-cap 2500`

Actual thinking time: `full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` (`bestplay_elapsed_ns`). Do **not** clip BestPlay elapsed. `--search-warmup-native` required. No `--turn-jsonl-out`.

## Seeds

- **100** clusters, **200** adjacent seat-swap games.
- Block **20299675–20299774** inclusive.
- `--base-seed 20299675 --games 200 --seat-swap-pairs`
- Games `2k` and `2k+1` share seed `20299675+k`.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-12, docs; no `--validate-only`; skipped unopened M-963/M-964 traces and already-analyzed M-965/M-966 result/trace JSON as scan exclusions):** experiment `*.json` **7336** listed paths after those skips; **1** zero-byte; **7335** objects; **0** parse failures; **0** JSON hits on **20299675–20299774**.
- Registry row **`RESERVED_NOT_INVOKED`** until re-hash, then **`INVOKED_RETIRED` immediately before the first match arm**. Never roll back.
- Never reuse M-966 `20299575–20299674`, M-965 `20299475–20299574`, M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`.

## Integrity

Stop immediately, retire the whole block, and **do not** analyze outcomes if any of:

1. Worktree HEAD ≠ `cf6cd80f…`; native `.pyd` / helper / Macondo / KWG / KLV2 mismatch vs freeze; M-963 helper used; M-963 depth-1 `agents.py` overlay present.
2. Wrong opponent/BotCode/workers/lexicon; missing `--search-rollout-depth 2` or `--search-total-decision-deadline-ms 2500`; candidates≠12; trials≠8; pool≠`equity_score_union`.
3. Constructor `ValueError` (M-962 class).
4. Fewer than 200 complete legal games or 100 pairs; illegal move; helper timeout; missing JSON/trace; seed ≠ `20299675 + game_index // 2`.
5. Missing/nonfinite wall/CPU; `games_detail` missing required BestPlay/context/helper/CPU keys; `context_error` not in `{ "", "context deadline exceeded" }`; helper returncode ≠ 0; helper-trace count ≠ Macondo decisions.
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s sum of actual engine decision walls > **36000** s.
7. Interim peek of spreads/ratios; replacement games; writing into M-962…M-966 result/trace paths.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Same estimators and hurdles as M-966:

**Strength:** pair mean `d̄` (n=100); `d̄ ≥ +8` **and** one-sided 95% LB `> 0`.

**Efficiency (wall):** geometric mean of pair ratios of actual engine decision walls; one-sided 95% UB **< 1.00**.

**Secondary CPU:** cannot pass efficiency.

Both co-primaries required. Deadline overrun is reported, not an efficiency pass by itself.

## Decision rule

| Result | Action |
| --- | --- |
| Hash mismatch vs freeze | Do not start. Block stays `RESERVED_NOT_INVOKED` unless an arm was already marked `INVOKED_RETIRED`. |
| Both hurdles pass, integrity complete | Measured rung clear of **this opt-in depth-2 capped package** vs this SIMMING pin. **Do not** change champion defaults. Milestone commit only after route-required correctness. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **FAIL** or **INCONCLUSIVE** as registered. No retune on these seeds. No milestone commit. LOOP **ACTIVE**. |
| Integrity stop | Retire the block. No outcome inference. |

## Authorized launch (director)

After freeze-path re-hash **MATCH** and seed row `INVOKED_RETIRED`, invoke **once** the hidden `Start-Process` in `M-967_launch.ps1`. No retries.

## Artifacts

| Path | Role |
| --- | --- |
| `experiments/M-967_depth2_deadline_macondo_preregistration.md` | this freeze |
| `experiments/M-967_candidate_freeze_manifest.json` | hashes |
| `experiments/M-967_launch.ps1` | detached launcher |
| `docs/plan/benchmark-seeds.md` | **20299675–20299774** |
| `experiments/M-967_results.json` | after complete panel only |
| `experiments/M-967_helper_trace.jsonl` | helper IPC (not BestPlay wall) |
| `experiments/M-967_panel_stdout.log` / `_stderr.log` | child stdio |
| `experiments/M-967_process_status.json` | exit/UTC/exists booleans |
| `experiments/M-967_integrity_audit.json` | outcome-blind audit after exit |
| `experiments/M-967_analysis.md` / `.json` | one-shot analysis after integrity pass |

No NASPA. No NWL23 cloud transfer. GPL Macondo/MAGPIE are behavioral references only; no source copied.

## Appendix — Integrity stop (2026-12-12)

This appendix records an **INTEGRITY STOP**. It does **not** change the frozen M-967 question, gates, analysis estimators, or seed identities. **NO STRENGTH ANALYSIS.** **NO INFERENCE** of spreads, win rates, wall ratios, CPU ratios, or means. **Do not retry. Do not reuse 20299675–20299774.** `M-967_results.json` was never written. Helper-trace play/stdout payloads were **not** opened for this closeout.

**Exact failure (integrity/process/logs only):** panel child `panel_exit_code=1`. After **144/200** outcome-blind stdout progress lines (last line `game 144/200 seed=20299746`), Macondo helper `macondo-cgp-bot-v0.13.9-context-bound-m964.exe` helper-trace record **1808/1808** returned **returncode=2** (`timed_out=false`, `cpu_limit_fired=false`). stderr: `RuntimeError` from worktree `macondo_client.py:617` wrapping helper exit 2; helper `stderr_tail` contains JSON log `error=context deadline exceeded` `message=abdada-error` then `panic: runtime error: index out of range [0] with length 0` in `github.com/domino14/macondo/ai/bot.endGameBest` (`elite.go:166`). UTC window `2026-12-12T05:20:52Z`–`2026-12-12T07:02:50Z` (**6118** s; under 57600 s cap). Prereg Integrity items **4** and **5** fail. Not a Python communicate/watchdog timeout. Go panic after context deadline exceeded is an **opponent-helper process failure**, not a Mitsake constructor `ValueError`.

| Artifact | Role |
| --- | --- |
| `experiments/M-967_integrity_audit.json` | SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c`; overall **fail**; `strength_analysis=prohibited` |
| `experiments/M-967_process_status.json` | SHA-256 `bccb743c1d0b898a10e6d80857f648e5c72b38ce0d058c5f32916d4b93649223`; exit **1**; `results_json_exists=false` |
| `experiments/M-967_panel_stdout.log` | **144** seed/index progress lines; no trailing JSON echo |
| `experiments/M-967_panel_stderr.log` | helper exit 2 / `endGameBest` panic traceback |
| `experiments/M-967_helper_trace.jsonl` | **1032071** bytes; **retain**; play/score fields **not inspected** this closeout |
| `experiments/M-967_results.json` | **absent** |
| `experiments/M-967_launch.ps1` | SHA-256 `425014c7e5067da413c7ff94ec966cd96f5900cea4a1b2f85a0fbccde191a221` |
| `experiments/M-967_candidate_freeze_manifest.json` | SHA-256 `ea3b98060ff7a968206c2d35c82e37515e8f9311bdfd9231761c86a12626aa41` |

No M-968 launch, no tests, no engine edit, no champion-default change, no commit.
