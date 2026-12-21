# M-968 — opt-in serial depth-2 + 5000 ms total-decision deadline vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-12 **before** any M-968 match arm, helper call, or official-seed transition. Seeds **20299775–20299874** `RESERVED_NOT_INVOKED` only. **Not invoked. Not launched. Pending authorization.** Champion defaults **unchanged**.

**Class:** external strength **and** efficiency comparison of the **same** opt-in serial Rust depth-2 candidate as closed M-967 against pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected M-964 helper** and the **M-966 telemetry-persistence harness**. **Only** the matched per-decision wall ceilings change: **2500 ms → 5000 ms** on **both** Mitsake and Macondo. Not champion defaults. Not a retune of closed M-966 depth-1. **No** champion promotion. **No M-967 strength outcome was observed.**

**Experiment ID:** `M-968` (exact-ID search of live route files found no prior M-968).

## Why this candidate (same freeze; ceiling change is helper-integrity only)

M-967 used the same opt-in serial depth-2 `equity_score_union` 12×8 package with matched **2500 ms** ceilings and **INTEGRITY-STOPPED**. `M-967_results.json` is absent. Integrity audit `experiments/M-967_integrity_audit.json` SHA-256 `874bf9e51046fab78eee3d8c9ae550d6c76be8972692a687b5ff598a0a2a4a9c` overall **fail**; `outcome_analysis_prohibited=true`. Exact audited failure: after **144/200** progress lines, Macondo helper record **1808** returned **2**; `context deadline exceeded` led to Macondo v0.13.9 `endGameBest` panic at `elite.go:166`. Seeds **20299675–20299774** stay `INVOKED_RETIRED` forever. **No retry/reuse of that block.** **No M-967 spread, wall, CPU, or win-rate statistic exists or is inferred.**

This registration copies **no new engine behavior**. Native source/build, helper binary, worktree HEAD `cf6cd80f`, 12×8 `equity_score_union`, `reply_eval=max_score`, one worker, and champion defaults stay as frozen for M-967. The **only** prospective protocol change is matched per-decision ceilings **5000 ms** (`--search-total-decision-deadline-ms 5000`, `--search-rollout-depth-ms-cap 5000`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=5.0`). Motivation is **only** the audited opponent-helper deadline panic. Strength/efficiency hurdles are **unchanged**.

M-966 depth-1 **FAIL** stands; do **not** retune it or reuse **20299575–20299674**. M776 / EX-283–286 remain distinct closed packages.

**Question (frozen):** On the same host, lexicon, rules, **one worker each**, and matched **5000 ms** per-decision wall ceilings, is the opt-in candidate

serial Rust **depth-2** `equity_score_union` **12×8**, `total_decision_deadline_ms=5000`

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
| `reply_eval` | `max_score` |
| `rollout_utility` | `legacy` |
| Allocator / rack | `uniform` / `uniform` |
| Exact endgame | on; tile threshold **6** |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Parallel / M752 / BAI / PEG / late-depth / bag-cycle | **off** |

Champion remains `champion-guarded-legacy-depth1` with `total_decision_deadline_ms=None`.

## Isolated tree

Worktree `C:\GitHub\scrabble-wt-m967-depth2-deadline` at detached **`cf6cd80f7ba9545256b1a399a4bfde6c51121958`** (same frozen source as M-967; **no** engine edit this cycle). Engine native source is that HEAD (depth-2 deadline contract). **Do not** copy M-963 depth-1 deadline `agents.py`.

**Authorized harness-only overlays** (already-measured M-964/M-966 helper+telemetry path; not search policy):

- `mitsake/scripts/run_bench_external.py` + focused merge test (wrapper telemetry whitelist)
- `mitsake/scripts/m962_outcome_blind_panel.py` + focused wrapper tests
- `mitsake/scrabble_engine/macondo_client.py` + `tests/test_macondo_bestplay_wall.py` (fractional env timeout / allowed `context deadline exceeded`)
- `mitsake/tests/test_m967_depth2_deadline_package.py` (constructor freeze: positive deadline requires `rollout_depth=2`)

Interpreter: `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`. `PYTHONPATH` = worktree `mitsake`. Record loaded `.pyd` SHA-256 before the first game. **Do not rebuild** unless a freeze-path re-hash mismatches.

## Opponent pin

Same binaries as M-967. Re-hash immediately before invocation; mismatch stops without invoking seeds.

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`SIMMING_BOT`) |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` SHA-256 `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` |
| Helper (corrected) | `.tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` |
| Do **not** use | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` SHA-256 `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` |
| Go module | `github.com/domino14/macondo` v0.13.9 `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| NWL23.kwg | SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| Native `.pyd` | SHA-256 `d24e24759954f70651f11b453747a0220e40afe7db9dffe68b84fd19b6147a46` |
| SIM threads | **1** |
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=5.0` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (**infrastructure only**; **not** thinking time) |

Stage A reuse: `M-964_seedless_helper_diagnostic.json` SHA-256 `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7` **only** while helper/source hashes still match. Do **not** re-run Stage A. Do **not** open M-963/M-964 traces. Do **not** reopen M-965/M-966/M-967 artifacts for outcomes. Do **not** open `M-967_helper_trace.jsonl` play/score fields.

## Matching and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge. One search worker each.

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=5.0`
- Mitsake: `--search-total-decision-deadline-ms 5000` and `--search-rollout-depth-ms-cap 5000`
- Watchdog: `MACONDO_CGP_BOT_TIMEOUT_SIM=600` is **not** thinking time and is **not** a matched ceiling.

Actual thinking time: `full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` (`bestplay_elapsed_ns`). Do **not** clip BestPlay elapsed. `--search-warmup-native` required. No `--turn-jsonl-out`.

## Seeds

- **100** clusters, **200** adjacent seat-swap games.
- Block **20299775–20299874** inclusive.
- `--base-seed 20299775 --games 200 --seat-swap-pairs`
- Games `2k` and `2k+1` share seed `20299775+k`.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-12, docs; no `--validate-only`; harness BOM-aware JSON parser; skipped unopened `M-965_results.json` / `M-966_results.json` and named helper-trace paths):** experiment `*.json` **7341** listed paths; **2** skipped unopened results JSON; **1** zero-byte; **7338** objects; **0** parse failures; **0** JSON hits on **20299775–20299874**. Lifecycle overlap **none**. `TASK.md` / `AGENT_CURRENT.md` named **20299775** only as next-unused pointer (ignored).
- Registry row **`RESERVED_NOT_INVOKED`**. This task does **not** set `INVOKED_RETIRED` and does **not** launch. A later authorized session re-hashes freeze paths, then sets **`INVOKED_RETIRED` immediately before the first match arm**. Never roll back.
- Never reuse M-967 `20299675–20299774`, M-966 `20299575–20299674`, M-965 `20299475–20299574`, M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`.

## Integrity

Stop immediately, retire the whole block, and **do not** analyze outcomes if any of:

1. Worktree HEAD ≠ `cf6cd80f…`; native `.pyd` / helper / Macondo / KWG / KLV2 mismatch vs freeze; M-963 helper used; M-963 depth-1 `agents.py` overlay present.
2. Wrong opponent/BotCode/workers/lexicon; missing `--search-rollout-depth 2` or `--search-total-decision-deadline-ms 5000`; candidates≠12; trials≠8; pool≠`equity_score_union`; Macondo env timeout ≠ `5.0`.
3. Constructor `ValueError` (M-962 class).
4. Fewer than 200 complete legal games or 100 pairs; illegal move; helper timeout; missing JSON/trace; seed ≠ `20299775 + game_index // 2`.
5. Missing/nonfinite wall/CPU; `games_detail` missing required BestPlay/context/helper/CPU keys; `context_error` not in `{ "", "context deadline exceeded" }`; helper returncode ≠ 0; helper-trace count ≠ Macondo decisions.
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s sum of actual engine decision walls > **36000** s.
7. Interim peek of spreads/ratios; replacement games; writing into M-962…M-967 result/trace paths.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Same estimators and hurdles as M-966 / M-967 (unchanged):

**Strength:** pair mean `d̄` (n=100); `d̄ ≥ +8` **and** one-sided 95% Student-t LB `> 0`.

**Efficiency (wall):** geometric mean of pair ratios of actual whole-game engine decision walls; one-sided 95% UB **< 1.00**.

**Secondary CPU:** cannot pass efficiency.

Both co-primaries required. Deadline overrun is reported, not an efficiency pass by itself.

## Decision rule

| Result | Action |
| --- | --- |
| Hash mismatch vs freeze | Do not start. Block stays `RESERVED_NOT_INVOKED` unless an arm was already marked `INVOKED_RETIRED`. |
| Both hurdles pass, integrity complete | Measured rung clear of **this opt-in depth-2 5000 ms package** vs this SIMMING pin. **Do not** change champion defaults. Milestone commit only after route-required correctness. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **FAIL** or **INCONCLUSIVE** as registered. No retune on these seeds. No milestone commit. LOOP **ACTIVE**. |
| Integrity stop | Retire the block. No outcome inference. |

## Authorized launch (director; **not this task**)

This document **does not authorize** `Start-Process`. After a later freeze-path re-hash **MATCH** and seed row `INVOKED_RETIRED`, invoke **once** the hidden `Start-Process` in `M-968_launch.ps1`. No retries. Exact hidden form (do **not** run now):

`Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -WorkingDirectory 'C:\GitHub\scrabble' -WindowStyle Hidden -ArgumentList @('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File','C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-968_launch.ps1')`

## Artifacts

| Path | Role |
| --- | --- |
| `experiments/M-968_depth2_deadline_macondo_preregistration.md` | this freeze |
| `experiments/M-968_candidate_freeze_manifest.json` | hashes |
| `experiments/M-968_launch.ps1` | detached launcher (**not run**) |
| `docs/plan/benchmark-seeds.md` | **20299775–20299874** `RESERVED_NOT_INVOKED` |
| `experiments/M-968_results.json` | after complete panel only |
| `experiments/M-968_helper_trace.jsonl` | helper IPC (not BestPlay wall) |
| `experiments/M-968_panel_stdout.log` / `_stderr.log` | child stdio |
| `experiments/M-968_process_status.json` | exit/UTC/exists booleans |
| `experiments/M-968_integrity_audit.json` | outcome-blind audit after exit |
| `experiments/M-968_analysis.md` / `.json` | one-shot analysis after integrity pass |

No NASPA. No NWL23 cloud transfer. GPL Macondo/MAGPIE are behavioral references only; no source copied.

## Appendix — one-shot analysis (2026-12-12; criteria unchanged)

Integrity **pass** (`M-968_integrity_audit.json` SHA-256 `f4ab4e74e0460c4412d941cf2eb3e8375b9ff903af34d4640822ddd8563fc1f4`; 76/76). One-shot analysis `M-968_analysis.md` / `M-968_analysis.json`: overall **FAIL**. Strength pair-mean **4.315**, two-sided 95% CI **[-9.85671249279483, 18.48671249279483]**, one-sided 95% LB **−7.543877664480644** **FAIL**. Wall geo **0.19058352141263737**, one-sided 95% UB **0.2018741208741401** **PASS**. Both required. Seeds **20299775–20299874** `INVOKED_RETIRED` permanently. Champion defaults unchanged. No retune. No milestone commit.
