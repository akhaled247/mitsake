# M-970 — serial depth-2 opponent rack-out settlement vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-12 **before** any M-970 match arm, helper call, or official-seed transition. Isolated worktree `C:\GitHub\scrabble-wt-m970-rackout-macondo` at HEAD `cf6cd80f`. Shared mixed checkout and `C:\GitHub\scrabble-wt-m970-reply-rackout` are **not** the panel tree. Champion defaults **unchanged**. Seeds **20299975–20300074** stay `RESERVED_NOT_INVOKED` until immediately before the first arm.

**Class:** external strength **and** efficiency comparison of the **already-reviewed** serial-legacy bagless opponent rack-out settlement (closed correctness diagnostic; fixtures/seed **not** reused) against pinned Macondo v0.13.9 `SIMMING_BOT`. **Not** a conversion of that diagnostic in place. **Not** a retune of closed M-968 12×8/5000 ms, M-969 `score_exch`, or M-966 depth-1 deadline. **No** champion promotion.

**Experiment ID:** `M-970` (exact-ID search of live route files found no prior M-970).

## Why this candidate

M-969 **INTEGRITY-STOPPED**: nonempty Macondo `context_error` at decision 0; no `M-969_results.json`; seeds **20299875–20299974** `INVOKED_RETIRED` permanently; **no strength inference**. Do **not** inspect M-969 play/score/win/spread. Do **not** retry that block. Exact `context_error` text was unobserved at closeout; wrapper class was the M-963 empty-only validator. This route may apply a **minimal harness correction**: accept `context_error ∈ {"", "context deadline exceeded"}` with unclipped BestPlay elapsed and persist wrapper telemetry (M-965/M-966 class). That is **not** the engine candidate.

The engine candidate is the reviewed rack-out settlement already present on production `depth2_trial_value` (`terminal_outplay_exact=true`): after a legal opponent placement empties the in-trial opponent rack and the hypothetical bag is empty, return accumulated root-perspective value minus twice remaining root rack face value with `complete=true`, before opponent leave or own-response. Root bagless-outplay branch unchanged. Mode 1 shares the apply path; `counter_search_reply` selection unchanged. Closed diagnostic fixtures **12120101** family / diagnostic RNG **must not** be reused.

**Question (frozen):** On the same host, lexicon, rules, **one worker each**, and matched **5000 ms** per-decision wall ceilings, is the opt-in candidate

serial Rust **depth-2**, champion-count **6×4**, `candidate_pool=equity`, `depth2_inner_eval=score`, rack-out settlement on, `total_decision_deadline_ms=10000`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` with the corrected M-964 helper?

Matched **10000 ms** ceilings are the prospective M-970 preflight amendment below; the original 5000 ms smoke failed the owner's strict context-error gate. They are **not** a retune of the closed M-968 12×8 package.

## Candidate package

| Knob | Frozen value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | **2** (opt-in; champion remains 1) |
| `rollout_depth_ms_cap` | **10000** |
| `total_decision_deadline_ms` | **10000** (opt-in; **not** a default) |
| Candidates × trials | **6 × 4** (champion counts; **not** closed 12×8) |
| `candidate_pool` | `equity` (champion default pool) |
| `depth2_inner_eval` | `score` (**not** `score_exch`) |
| `reply_eval` | `max_score` |
| `rollout_utility` | `legacy` |
| Allocator / rack | `uniform` / `uniform` |
| Exact endgame | on; tile threshold **6** |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Parallel / M752 / BAI / PEG / late-depth / bag-cycle / inner exchanges | **off** |
| Algorithmic delta vs HEAD | opponent bagless rack-out settlement in `search.rs::depth2_trial_value_with_terminal_mode` only |

Champion remains `champion-guarded-legacy-depth1` with `total_decision_deadline_ms=None`, `rollout_depth=1`, `depth2_inner_eval="score"`.

## Isolated tree

**Panel worktree** `C:\GitHub\scrabble-wt-m970-rackout-macondo` (HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958`).

**Engine candidate (algorithmic):**

- `mitsake/scrabble_native/src/search.rs` (opponent rack-out settlement + fixture Q so incremental-mask unit test still reaches own-response)
- `mitsake/tests/test_m943_legacy_terminal_diagnostic.py` / `test_m944_legacy_terminal_diagnostic.py` (independent max-score-reply oracle for opponent outplay; rationale: HEAD equality-to-old-value was wrong once opponent can rack out)
- untracked regression `mitsake/tests/test_legacy_depth2_reply_rackout.py` + frozen diagnostic script (baseline JSON **not** edited)

**Harness-only overlay (M-969 integrity class; not search policy):**

- `mitsake/scrabble_engine/macondo_client.py` + `tests/test_macondo_bestplay_wall.py` (allow `""` or `"context deadline exceeded"`)
- `mitsake/scripts/run_bench_external.py` + `tests/test_bench_external.py` (persist wrapper telemetry keys)
- `mitsake/scripts/m962_outcome_blind_panel.py` + `tests/test_m962_outcome_blind_panel.py` (same allowed `context_error` set; nonnegative BestPlay walls including 0; isolated native site)

Compiled native: `maturin build --release` with `CARGO_TARGET_DIR=...\target-m970iso`; wheel extracted to `C:\GitHub\scrabble-wt-m970-rackout-macondo\mitsake\isolated_native_site`. Shared `C:\GitHub\scrabble\mitsake\.venv` is **not** installed into or mutated. Interpreter remains `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe` for third-party imports only. Do **not** set `MITSAKE_PANEL_ALLOW_LIVE_HEAD`. Do **not** use the shared mixed checkout, `scrabble-wt-m970-reply-rackout`, or `scrabble-wt-m969-score-exch`.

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
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (**infrastructure only**; **not** thinking time) |

Stage A reuse: `M-964_seedless_helper_diagnostic.json` SHA-256 `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7` **only** while helper hashes still match, **plus** a fresh M-970 non-inferential helper-contract smoke (`ok` or `cap` only; no play/score persistence). Do **not** open M-963/M-964/M-967/M-969 helper traces for play/score. Do **not** reopen M-965/M-966/M-968 artifacts for retune.

## Matching and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge. One search worker each.

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0`
- Mitsake: `--search-rollout-depth 2 --search-candidates 6 --search-trials 4 --search-candidate-pool equity --search-total-decision-deadline-ms 10000 --search-rollout-depth-ms-cap 10000`
- Watchdog: `MACONDO_CGP_BOT_TIMEOUT_SIM=600` is **not** thinking time.

Actual thinking time: `full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` (`bestplay_elapsed_ns`). Do **not** clip BestPlay elapsed. `--search-warmup-native` required. No `--turn-jsonl-out`.

## Seeds

- **100** clusters, **200** adjacent seat-swap games. Sample size chosen **before** any M-970 outcomes.
- Block **20299975–20300074** inclusive.
- `--base-seed 20299975 --games 200 --seat-swap-pairs`
- Games `2k` and `2k+1` share seed `20299975+k`.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-12):** lifecycle table had **no** prior row for **20299975–20300074**. Vault experiment files listed **16052**; helper jsonl **skipped unopened** (**3060**); JSON parse **7268** objects / **80** historical unreadable (still regex-scanned); word-boundary hits **only** M-969 prereg next-unused pointer **20299975** (ignored as pointer) and this prereg. TASK/AGENT_CURRENT named **20299975** only as next-unused (ignored). No JSON seed-field consumption of this block.
- Registry row **`RESERVED_NOT_INVOKED`**. Set **`INVOKED_RETIRED` immediately before** the first match arm. Never roll back.
- Never reuse M-969 `20299875–20299974`, M-968 `20299775–20299874`, M-967 `20299675–20299774`, M-966 `20299575–20299674`, M-965 `20299475–20299574`, M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`. Closed rack-out diagnostic fixtures are **not** official seeds and are **not** reused here.

## Integrity

Stop immediately, retire the whole block, and **do not** analyze outcomes if any of:

1. Worktree HEAD ≠ `cf6cd80f…`; native `.pyd` / helper / Macondo / KWG / KLV2 mismatch vs freeze; `.pyd` loaded from shared `mitsake/.venv`; M-963 helper used; panel run from shared mixed checkout or `scrabble-wt-m970-reply-rackout`.
2. Wrong opponent/BotCode/workers/lexicon; missing `--search-rollout-depth 2` or `--search-total-decision-deadline-ms 10000`; candidates≠6; trials≠4; pool≠`equity`; inner-eval=`score_exch`; Macondo env timeout ≠ `10.0`.
3. Constructor `ValueError` (M-962 class).
4. Fewer than 200 complete legal games or 100 pairs; illegal move; helper timeout/nonzero returncode; missing JSON/trace; seed ≠ `20299975 + game_index // 2`.
5. Missing/nonfinite wall/CPU; `games_detail` missing required BestPlay/context/helper/CPU keys; `context_error` not in `{ "", "context deadline exceeded" }`; helper-trace count ≠ Macondo decisions.
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s sum of actual engine decision walls > **36000** s.
7. Interim peek of spreads/ratios; replacement games; writing into M-962…M-969 result/trace paths; inspecting M-969 helper play/score fields.

Pre-invocation helper smoke must classify as `ok` or `cap` with helper `returncode=0`. If isolation, test, helper, pin, or protocol is uncertain, keep seeds `RESERVED_NOT_INVOKED` and stop.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Same estimators and hurdles as M-966 / M-968 (unchanged):

**Strength:** pair mean `d̄` (n=100); `d̄ ≥ +8` **and** one-sided 95% Student-t LB `> 0`.

**Efficiency (wall):** geometric mean of pair ratios of actual whole-game engine decision walls; one-sided 95% UB **< 1.00**.

**Secondary CPU:** cannot pass efficiency.

Both co-primaries required. Deadline overrun is reported, not an efficiency pass by itself.

After the authorized panel exits, **stop for a separate outcome-blind integrity audit**. Do **not** inspect spreads/wins in the launching session.

## Decision rule

| Result | Action |
| --- | --- |
| Hash mismatch vs freeze; helper smoke fail; test/isolation uncertain | Do not start. Block stays `RESERVED_NOT_INVOKED` unless an arm was already marked `INVOKED_RETIRED`. |
| Both hurdles pass, integrity complete | Measured rung clear of **this opt-in depth-2 6×4 rack-out package** vs this SIMMING pin. **Do not** change champion defaults. Milestone commit only after route-required correctness **and** registered external hurdle. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **FAIL** or **INCONCLUSIVE** as registered. No retune on these seeds. No milestone commit. LOOP **ACTIVE**. |
| Integrity stop | Retire the block. No outcome inference. |

## Authorized launch

After freeze-path re-hash **MATCH**, helper smoke **PASS**, and seed row `INVOKED_RETIRED`, invoke **once** the hidden `Start-Process` in `M-970_launch.ps1`. No retries.

`Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -WorkingDirectory 'C:\GitHub\scrabble' -WindowStyle Hidden -ArgumentList @('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File','C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-970_launch.ps1')`

## Artifacts

| Path | Role |
| --- | --- |
| `experiments/M-970_rackout_macondo_preregistration.md` | this freeze |
| `experiments/M-970_candidate_freeze_manifest.json` | hashes |
| `experiments/M-970_launch.ps1` | detached launcher |
| `experiments/M-970_helper_contract_smoke.json` | non-inferential helper classification |
| `docs/plan/benchmark-seeds.md` | **20299975–20300074** |
| `experiments/M-970_results.json` | after complete panel only |
| `experiments/M-970_helper_trace.jsonl` | helper IPC (not BestPlay wall) |
| `experiments/M-970_panel_stdout.log` / `_stderr.log` | child stdio |
| `experiments/M-970_process_status.json` | exit/UTC/exists booleans |
| `experiments/M-970_integrity_audit.json` | outcome-blind audit after exit |

No NASPA. No NWL23 cloud transfer. GPL Macondo/MAGPIE are behavioral references only; no source copied.

## Prospective preflight amendment (before second unofficial smoke; official seeds still RESERVED_NOT_INVOKED)

The first unofficial smoke `97000001` completed legally (helper rc 0, no watchdog or illegal turn), but 11/12 BestPlay decisions recorded `context_error="context deadline exceeded"`. This is a **failed** strict smoke, not an accepted cap. The Go helper creates a 5-second `context.WithTimeout` before `BestPlay`; Macondo `elite.go::nonEndgameBest` calls `simmer.Simulate(ctx)`, which can run to the context deadline. A successful helper return does not prove a clean BestPlay context. A larger deadline is a testable preflight hypothesis, **not** a guarantee: if Macondo always simulates to the deadline, this attempt must fail and the official block must remain uninvoked. No score, play, winner, or spread from the first smoke was inspected.

Before any further helper call, set **both** Macondo context and Mitsake total-decision/rollout ceilings to **10 seconds**, keeping all other candidate knobs, pins, seed block, and both strength/efficiency hurdles unchanged. The 600-second helper watchdog is infrastructure, not decision time. Use exactly one new nonofficial smoke seed **97000002**; retain all `97000001` artifacts and do not overwrite them. Require one complete legal game, exact frozen hashes and loaded isolated native extension, every decision's `context_error == ""`, helper returncodes 0, no watchdog/cpu-limit/illegal turn, and matching decision/trace counts. Never whitelist or suppress context errors to pass this strict gate.

Operational projection **before** the new smoke: the failed smoke had 12 Macondo decisions in one complete game. At 10 seconds, a 200-game projection at that observed decision count is `200 × 12 × 10 = 24000` seconds per side, below the registered **36000** seconds per-side actual-decision-wall limit. Two sides' ceiling sums project to **48000** seconds, leaving **9600** seconds for setup/IPC under the **57600**-second panel monotonic cap (48 seconds/game); this is an estimate, **not** a maximum-turn guarantee. The 600-second helper watchdog gives headroom per call, but cannot be counted as thinking time. Before invoking official seeds, recompute projection from the new smoke's decision counts and observed non-decision overhead; refuse launch if projected either side or panel wall would exceed the original limits. Enforce the original limits during panel monitoring; do not extend them.

If the new smoke fails any strict gate, record the exact blocker, keep official seeds `RESERVED_NOT_INVOKED`, and do not run the panel. If it passes and all freeze checks match, transition `20299975–20300074` to `INVOKED_RETIRED` immediately before **one** authorized 100-pair/200-game launch. Stop at process/integrity monitoring; outcome analysis is separate and not authorized by this amendment. No full-suite rerun, commit, stage, reset, clean, push, or default change.

## Amended smoke disposition (integrity only; no official panel)

Exactly one amended smoke ran on **97000002** at matched **10-second** ceilings after focused changed-surface tests (**92 passed**). Frozen source/compiled native/helper/Macondo/KWG/KLV2 hashes matched; loaded native path/hash matched isolated site. The one game completed (`end_reason=playout`, `truncated=false`), panel exit **0**, **11/11** helper records matched Macondo decision count, all helper rc **0**, no watchdog/CPU-limit flags or illegal-turn field. **10/11** Macondo BestPlay context errors were `"context deadline exceeded"` (one empty). Strict zero-error owner gate **FAILED**. This confirms that increasing the context to 10 seconds does not make Macondo SIMMING reliably complete before its deadline on this seed; no assertion is made about a further budget.

Official block **20299975–20300074** remains **RESERVED_NOT_INVOKED**. `M-970_launch.ps1` was **not run**; no official strength outcomes exist, no strength fields inspected, and no retry is authorized on this route. Preserve the prior 97000001 smoke and all amended smoke artifacts. Integrity-only report: `experiments/M-970_amended_smoke_97000002_integrity.json` (panel JSON, trace, stdout and stderr separately retained; do not inspect their outcome fields). Any future method to make BestPlay terminate cleanly needs a separately preregistered protocol and fresh nonofficial smoke; do not weaken the zero-context-error gate or alter the frozen co-primary strength/efficiency hurdles after seeing outcomes.

## Retrospective source-level blocker (after both failed smokes; not a protocol amendment)

Diagnosis `session_checkpoints/2026-12-12-m970-source-deadline-diagnosis.md` traces the exact helper module's **v0.13.9** Macondo source, not the local v0.13.8 checkout. `SIMMING_BOT` has no inference; its main `BestPlay` calls `Simulate(ctx)` without an exposed helper-controlled maximum iteration count. Macondo's Stop99 statistical/ply-scaled stop is not a time guarantee, and its simmer treats deadline expiry as ordinary completion; the helper independently records the expired context even when it emits a legal move with rc 0. The helper's inference-iteration settings do not cap SIMMING. No source-backed helper-only bounded-work configuration preserving opponent identity and the matched, strict zero-error protocol was found. This investigation ran **no additional smoke, tests, official games, or outcome analysis**. The official block remains `RESERVED_NOT_INVOKED` and M-970's frozen acceptance criteria remain unchanged. A future bounded-main-simulation implementation would require a separately pinned opponent/protocol and prospective nonofficial validation, not a retry or quiet correction of this freeze.
