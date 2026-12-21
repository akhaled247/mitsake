# M-966 — M-965 candidate vs Macondo v0.13.9 SIMMING (telemetry persistence fix; fresh seeds)

**Status:** **FAIL** (2026-12-12 one-shot analysis). Integrity gate previously **pass**. Official block **20299575–20299674** is `INVOKED_RETIRED` **permanently**. Strength hurdle **FAIL**; wall-efficiency co-primary **PASS**. Both hurdles were required. Champion defaults **unchanged**. No retune. No milestone commit. LOOP **ACTIVE**. Artifacts: `M-966_analysis.md` / `M-966_analysis.json`.

## Operational amendment (2026-12-11; prospective; recorded before any M-966 result)

This amendment is **operational only**. It does **not** change the question, sample size (100 pairs / 200 games), integrity gates, strength/efficiency thresholds, termination rules, or frozen candidate knobs.

**Removed:** the registration-session-only sentence that this session must not run the launcher, helper, or panel.

**Authorized launch procedure (director):** after this amendment, the director **may** start the detached launcher **only after** both of:

1. Re-hash the **full freeze** (every freeze-path file named in `M-966_candidate_freeze_manifest.json`) immediately before launch; any mismatch is an integrity stop and **does not** start the panel.
2. Transition official block **20299575–20299674** from `RESERVED_NOT_INVOKED` to `INVOKED_RETIRED` **immediately before the first match arm**. The launcher does **not** mutate the seed registry.

Then invoke the exact hidden `Start-Process` in **Detached launcher** below. Run **once**; never retry. At the time this amendment was recorded, none of `M-966_results.json`, `M-966_helper_trace.jsonl`, `M-966_process_status.json`, `M-966_panel_stdout.log`, or `M-966_panel_stderr.log` existed.

**Class:** external strength **and** efficiency comparison of the **same opt-in M-964/M-963 engine candidate** against pinned Macondo v0.13.9 `SIMMING_BOT` using the **same corrected helper**, after an **instrumentation-only** persistence fix. Not champion defaults. **No criteria changes** versus M-965 / M-964 Stage B. This prereg does **not** authorize pre-result commits or champion promotion / default changes.

**Experiment ID:** `M-966` (exact-ID search of the live route files found no prior M-966 experiment).

## M-965 is an instrumentation integrity failure only (not candidate strength)

M-965 completed an authorized outcome-blind panel. Verified integrity audit: `ai-vault-scrabble/AI_Vault/experiments/M-965_integrity_audit.json` (`audit_class` `INTEGRITY_ONLY`; `strength_analysis` `not_started`; `overall` `fail`). Passed: process exit **0**; **200** complete legal games; **100** adjacent seat-swap pairs; exact seeds **20299475–20299574**; freeze/pins; helper trace **3343** rows structurally clean; panel elapsed under **57600** s. Registered gate **failed** because official `games_detail` persisted **0/200** Macondo BestPlay/context/helper/CPU telemetry rows. Cause recorded in the audit: `merge_external_scores` dropped wrapper-attached fields (whitelist `_SEARCH_DIAG_KEYS` only). A designated Cursor audit agent opened `M-965_results.json`, `M-965_helper_trace.jsonl`, and panel stdout/stderr **for integrity-only** structure/protocol/telemetry checks. It did not inspect, compute, report, or persist scores, winners, spreads, win rates, timing ratios, or strength statistics. Strength analysis was **not started**. **This is not a candidate strength or efficiency FAIL.** Do **not** infer spread, win rate, or wall ratios from M-965. Do **not** reopen M-965 results/logs/trace **for outcomes**; future M-965 outcome analysis remains **prohibited** because the preregistered integrity gate failed. Keep M-963/M-964 traces/results **unopened**. Seeds **20299475–20299574** are `INVOKED_RETIRED` **permanently**; **no retry** of that block.

M-966 repeats the **same** pinned comparison and **exact** M-965 strength/efficiency/integrity gates on a **fresh** block, with **only** telemetry persistence fixed.

## Question (frozen; same as M-965 / M-964 Stage B)

On the same host, lexicon, rules, one worker, and matched 2500 ms **per-decision wall ceilings**, is the **opt-in candidate**

`champion-guarded-legacy-depth1` **plus** `total_decision_deadline_ms=2500`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected** helper?

This measures the **capped candidate**, not un-capped champion defaults. Champion defaults remain `total_decision_deadline_ms=None`.

## Scoped source change (harness only)

**Before any match arm:** in worktree `C:\GitHub\scrabble-wt-m964-helper-deadline`, update `mitsake/scripts/run_bench_external.py` so wrapper-attached fields survive `merge_external_scores` into `games_detail`. Search behavior and engine behavior **unchanged**. Focused regression in `mitsake/tests/test_bench_external.py` must prove every required telemetry key survives with values and types intact.

Required keys (from M-962 `attach_and_validate_game_telemetry`):

- `macondo_bestplay_wall_ms_total`
- `macondo_bestplay_wall_ms_by_decision`
- `macondo_bestplay_context_errors`
- `macondo_process_cpu_seconds`
- `macondo_helper_wall_seconds_total`
- `macondo_helper_call_count`
- `macondo_helper_timed_out`
- `macondo_helper_cpu_limit_fired`
- `mitsake_process_cpu_seconds`

Do **not** modify the eight frozen engine files, the corrected helper, or the wrapper attach logic except as already frozen. Do **not** change champion defaults.

## Stage A — reuse of M-964 seedless helper contract (not strength)

**Do not re-run** the seedless helper diagnostic. Keep **20299575–20299674** `RESERVED_NOT_INVOKED` through final freeze/hash preflight; if and only if all hashes and output-absence checks pass, set it `INVOKED_RETIRED` immediately before starting the first arm; never roll back after that. **Do not** open M-963/M-964/M-965 traces or M-965 results.

Reuse is authorized **only** while helper/source/binary hashes **MATCH** the freeze (same as M-965).

| Item | Pin |
| --- | --- |
| Artifact | `ai-vault-scrabble/AI_Vault/experiments/M-964_seedless_helper_diagnostic.json` |
| Bytes | **333** |
| SHA-256 | `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7` |
| Role | one-call seedless helper contract evidence; **not** Macondo strength |

## Candidate package (match arm)

Same knobs as M-965 / M-964 / M-963:

| Knob | Frozen value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | 1 |
| `rollout_utility` | `legacy` |
| `reply_eval` | `max_score` |
| `reject_score_sacrifice_override` | `True` |
| Candidates × trials | 6 × 4 |
| Exact endgame | on; tile threshold **6** |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Pool / allocator / rack | champion defaults (`equity`, `uniform`, `uniform`) |
| Parallel / M752 / depth-2 packages | **off** |
| `total_decision_deadline_ms` | **2500** (opt-in; **not** a default) |

**Worktree / freeze.** `C:\GitHub\scrabble-wt-m964-helper-deadline`, branch `codex/m964-helper-deadline`, HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958`. Interpreter: `C:\GitHub\scrabble\mitsake\.venv`. The **only** authorized source delta versus the M-965 freeze is telemetry persistence in `run_bench_external.py` plus its focused test.

## Opponent pin

Re-hash immediately before any future invocation; mismatch stops without invoking seeds.

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`SIMMING_BOT`) |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` SHA-256 `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` |
| Helper (corrected; M-964 pin, reuse) | `.tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` (29042688 bytes) |
| M-963 helper (do not use) | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` SHA-256 `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` |
| Go module | `github.com/domino14/macondo` v0.13.9 `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| `MACONDO_DIR` / `MACONDO_DATA_PATH` | install root / `data` child (not equal) |
| NWL23.kwg | SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| SIM threads | **1** (`MACONDO_BOT_SIM_THREADS=1`, `GOMAXPROCS=1`) |
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (integrity only; **not** thinking time) |

No NWL23 cloud transfer. No NASPA contact.

Native `.pyd` SHA-256 `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549` (2979328 bytes).

## Matching, ceilings, and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge (legal moves only). **One search worker each.**

**Matched per-decision wall ceiling (2500 ms)** — a **cap**, not the efficiency endpoint:

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`
- Mitsake candidate: `--search-total-decision-deadline-ms 2500`

**Actual whole-game thinking time** is the sum of **engine decision walls** inside each completed game (`full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` from `bestplay_elapsed_ns`). Not the 2500 ms ceiling, not panel elapsed, not helper IPC `wall_seconds`, not watchdog. **Do not clip** BestPlay elapsed to the deadline.

`--search-warmup-native` required. No `--turn-jsonl-out`. No prefix peeking. Progress may show game index and seed only.

## Seeds (panel only; `RESERVED_NOT_INVOKED` through freeze/hash preflight)

- **100** fresh clusters, **200** adjacent seat-swap games.
- Block **20299575–20299674 inclusive**.
- `--base-seed 20299575 --games 200 --seat-swap-pairs` (do not pass `--preserve-agent-racks`).
- Games `2k` and `2k+1` share seed `20299575+k`; `game_index` 0/1 assigns seats.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-11, docs only; no `--validate-only`; M-965_results.json / M-965 logs / M-965 helper trace **excluded from this scan**—scan exclusion, not a global unopened claim; those files were previously opened for integrity-only checks. M-963/M-964 traces/results skipped unopened):** harness `decode_experiment_json_bytes` + `parse_experiment_json_text` + `payload_uses_seeds` on experiment `*.json` (**7333** files; **1** skipped `M-965_results.json`; **1** zero-byte skip; **7331** objects; **0** parse failures; **0** JSON seed hits on **20299575–20299674**). Lifecycle-table range overlap **none**. Word-boundary hits of **20299575** only in `TASK.md` / `AGENT_CURRENT.md` as the next-unused pointer (not a registration; ignored, same rule as M-965). Adjacent M-965 `20299475–20299574` is `INVOKED_RETIRED` and is not overlapped.
- Registry row is **`RESERVED_NOT_INVOKED` now**. Re-hash freeze paths, then set **`INVOKED_RETIRED` immediately before the first match arm**. Never roll back after `INVOKED_RETIRED`.
- Never reuse M-965 `20299475–20299574`, M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`, or any `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` block.

## Integrity (complete gate; all required before inferential analysis)

Stop immediately, retire **the whole** reserved block as `INVOKED_RETIRED` or `RETIRED_STOP` (never roll back), and **do not** analyze outcomes if any of:

1. Candidate worktree / native `.pyd` / binary / **corrected M-964 helper** / KWG / KLV2 hash mismatch vs freeze; or flag passed on an unfrozen tree; or the M-963 truncated helper is used.
2. Wrong opponent, BotCode ≠ `SIMMING_BOT`, workers ≠ 1, lexicon ≠ NWL23, extra search flags, or **missing** `--search-total-decision-deadline-ms 2500`.
3. Constructor/runtime `ValueError` on the deadline flag (M-962 class of setup failure).
4. Fewer than 200 complete legal games or 100 seat-swap pairs; truncated; illegal move; helper timeout/watchdog; missing panel JSON or helper-trace JSONL; seed ≠ `20299575 + game_index // 2`.
5. Missing/nonfinite wall or CPU fields; `games_detail` missing any required Macondo BestPlay/context/helper/CPU key on any game; `context_error` that is neither `""` nor exactly `context deadline exceeded`; helper returncode ≠ 0; helper-trace count ≠ Macondo decision count. Deadline-cap rows must keep **raw** nonnegative BestPlay elapsed (including 0).
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s **sum of actual engine decision walls** > **36000** s.
7. Any interim peek of spreads or ratios; any replacement game; writing into M-965/M-964/M-963 result/trace paths.

Deadline overrun, if present, is **reported**. It does not by itself pass or fail the efficiency co-primary.

M-965 criteria that were **unverifiable** solely because telemetry was dropped (`context_error_allowed_values_only`, `bestplay_elapsed_nonnegative_unclipped`, `positive_whole_game_macondo_wall_totals`, `helper_trace_count_equals_macondo_decisions`, `macondo_arm_decision_wall_le_36000s`) remain **required and verifiable** on M-966 after persistence is fixed. They are **not** waived.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Pairs `(2k, 2k+1)` for seed `s_k = 20299575 + k`, `k = 0…99`. Spread is Mitsake minus Macondo (`spread_search`).

**Primary strength.** Pair mean `d_k = (spread_0 + spread_1) / 2`. Report sample mean `d̄` (n=100), two-sided 95% Student-t CI (df=99), and one-sided 95% lower bound `d̄ - t_{0.95,99} SE(d)`.

**Strength hurdle (both required; same as M-965):** `d̄ ≥ +8` points/game **and** one-sided 95% lower bound `> 0`.

**Co-primary efficiency (wall).** Per game `T^M_g` = `full_decision_wall_ms_total / 1000`; `T^O_g` = `macondo_bestplay_wall_ms_total / 1000` (BestPlay, **not** helper `wall_seconds`). Zero/non-positive totals fail integrity.

`r_k = exp( 0.5 (log(T^M_{2k}/T^O_{2k}) + log(T^M_{2k+1}/T^O_{2k+1})) )`

Geometric mean of `{r_k}` and one-sided 95% upper bound on the log-t scale (df=99).

**Efficiency hurdle (same as M-965):** one-sided 95% upper bound **< 1.00**.

**Secondary CPU:** same geometric ratio on per-game process CPU. Cannot pass the efficiency co-primary.

## Decision rule

| Result | Action |
| --- | --- |
| Helper/source hash mismatch vs freeze | Do **not** start the panel. Do **not** reuse M-964 Stage A JSON. No outcome inference. Official block stays `RESERVED_NOT_INVOKED` unless a later authorized match arm is separately started (then `INVOKED_RETIRED` before that arm). |
| Both hurdles pass, integrity complete | Record as a **measured rung clear of this opt-in capped candidate** vs this pinned SIMMING package **with the corrected helper**. **Do not** change champion defaults. After complete integrity and route-required correctness, make the explicit scoped milestone commit of cycle-owned source and evidence per root `AGENTS.md`. Champion promotion remains separately governed by adoption criteria. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **INCONCLUSIVE** or **FAIL** as registered. **Do not** weaken gates. Keep LOOP **ACTIVE**. Do not retune on these seeds. **No** milestone commit. |
| Integrity stop | Retire the block. No outcome inference. |

Not `champion-promotion`. ENABLE ladder clears do not transfer.

## Artifacts (M-966 names only)

| Path | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-966_telemetry_persistence_macondo_preregistration.md` | this freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-966_candidate_freeze_manifest.json` | freeze of unchanged engine/helper/opponent/lexicon plus modified merge + focused test **plus launcher pin** |
| `ai-vault-scrabble/AI_Vault/experiments/M-966_launch.ps1` | detached panel launcher; SHA-256 `a80b822073e41267bf442d25224fd473fcd09dce89e1780fd7d8344659b23df2`; **6197** bytes |
| `docs/plan/benchmark-seeds.md` | **20299575–20299674** `RESERVED_NOT_INVOKED` until re-hash + `INVOKED_RETIRED` |
| `…/M-964_seedless_helper_diagnostic.json` | cited Stage A contract evidence (do not overwrite) |
| `…/M-965_integrity_audit.json` | M-965 outcome-blind integrity stop (no strength) |
| `…/M-966_results.json` | panel JSON **after** a complete authorized panel only |
| `…/M-966_helper_trace.jsonl` | helper IPC / CPU / watchdog (not BestPlay wall) |
| `…/M-966_panel_stdout.log` / `M-966_panel_stderr.log` | captured child stdout/stderr; launcher must not print these to the terminal |
| `…/M-966_process_status.json` | compact process status **after** the panel exits (exit code, UTC start/end, output-exists booleans; no scores/spreads/timing metrics) |
| `…/M-966_analysis.md` / `.json` | one-shot analysis after complete gate |

Do **not** write turn JSONL. Do **not** reopen `M-965_results.json`, M-965 logs, or `M-965_helper_trace.jsonl` **for outcomes** (prior integrity-only access only; outcome-field analysis remains prohibited because the M-965 integrity gate failed). Do **not** open `M-964_helper_trace.jsonl` or `M-963_helper_trace.jsonl` (those remain unopened). Do **not** overwrite M-965/M-964/M-963 files.

## Panel invocation (do not run until re-hash + seed `INVOKED_RETIRED`)

PowerShell. Candidate worktree + main `.venv`. Worktree wrapper. Corrected helper. `--search-total-decision-deadline-ms 2500`. No `--turn-jsonl-out`. 200 games, base seed **20299575**. Output names **M-966**.

```powershell
$repo = "C:\GitHub\scrabble-wt-m964-helper-deadline"
$root = "C:\GitHub\scrabble"
$py = "C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe"
$env:PYO3_PYTHON = $py
$env:SCRABBLE_ENGINE = "rust"
$env:MITSAKE_SEARCH_PARALLEL_WORKERS = "1"
$env:MACONDO_BOT_SIM_THREADS = "1"
$env:GOMAXPROCS = "1"
$env:MACONDO_BOT_DECISION_TIMEOUT_SEC = "2.5"
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = "600"
$env:MACONDO_DEFAULT_LEXICON = "NWL23"
$env:MACONDO_DIR = "$root\.tools\macondo-v0.13.9-localdata"
$env:MACONDO_DATA_PATH = "$root\.tools\macondo-v0.13.9-localdata\data"
$env:MACONDO_CGP_BOT_EXE = "$root\.tools\macondo-cgp-bot-v0.13.9-context-bound-m964.exe"
$env:MITSAKE_NWL23_KLV2_PATH = "$root\.tools\macondo-v0.13.9-localdata\data\lexica\gaddag\NWL23.klv2"
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = "$root\ai-vault-scrabble\AI_Vault\experiments\M-966_helper_trace.jsonl"
$env:EX043_OPPONENT_VERSION = "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT"
$env:PYTHONPATH = "$repo\mitsake"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

& $py "$repo\mitsake\scripts\m962_outcome_blind_panel.py" `
  --isolated-worktree $repo `
  --experiment-id M-966 `
  --base-seed 20299575 `
  --games 200 `
  --seat-swap-pairs `
  --macondo-opponent macondo-elite `
  --macondo-dir "$root\.tools\macondo-v0.13.9-localdata" `
  --lexicon lexicons\nwl23.txt `
  --search-total-decision-deadline-ms 2500 `
  --search-warmup-native `
  --json-out "$root\ai-vault-scrabble\AI_Vault\experiments\M-966_results.json"
```

Seeds **20299575–20299674** stay `RESERVED_NOT_INVOKED` until that re-hash, then `INVOKED_RETIRED` **before** the first arm. Never roll back. The launcher **does not** mutate the seed registry; the director performs `INVOKED_RETIRED` immediately before starting it.

### Detached launcher

Exact launcher path: `C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-966_launch.ps1`

SHA-256 `a80b822073e41267bf442d25224fd473fcd09dce89e1780fd7d8344659b23df2` (**6197** bytes). The script runs the panel Python command **once** (no retries) with the env/args above, refuses if `M-966_results.json` / `M-966_helper_trace.jsonl` / `M-966_process_status.json` / `M-966_panel_stdout.log` / `M-966_panel_stderr.log` already exist, captures all child stdout/stderr to those log files without displaying them, writes `M-966_process_status.json` only after the panel exits, and exits with the panel exit code.

Exact detached `Start-Process` (director only, after freeze-path re-hash and seed `INVOKED_RETIRED`):

```powershell
Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -WorkingDirectory 'C:\GitHub\scrabble' -WindowStyle Hidden -ArgumentList @('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File','C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-966_launch.ps1')
```

Do **not** add `RedirectStandardOutput` / `RedirectStandardError` to this `Start-Process`: those handles would create files before the launcher preflight. Child stdio capture is inside `M-966_launch.ps1`. Hidden window; no helper/game output to a terminal.

## Explicit non-claims

- Not a measurement of un-capped champion defaults.
- Not a default-depth, default-deadline, or worker-count promotion.
- M-965 is **instrumentation integrity failure only**, not a strength verdict.
- M-962, M-963, and interrupted M-964 Stage B produced **no** strength or efficiency evidence.
- Reused M-964 Stage A closes only the **seedless helper contract** hypothesis.
- Heuristic `score_rate` / `Moves/Sec` are not this court.
- Per-decision 2500 ms is not game-total thinking time.
- Helper watchdog / IPC wall is not Macondo BestPlay thinking time.
- Pre-result commits and champion-registry / default edits are out of scope.
- Do not infer anything from M-965 results/logs/trace (integrity-only access already occurred; outcome fields were not analyzed or reported; further outcome analysis is prohibited) or from unopened M-964/M-963 traces/results.

## Integrity appendix (2026-12-11; outcome-blind; no strength)

Authorized panel completed once. Outcome-blind audit `experiments/M-966_integrity_audit.json` overall **pass** (`audit_class` `INTEGRITY_ONLY`; `strength_analysis` `not_started`). A designated Cursor audit agent opened `M-966_results.json`, `M-966_helper_trace.jsonl`, `M-966_process_status.json`, and panel stdout/stderr **for integrity/protocol only**. It did not inspect, compute, report, or persist scores, winners, spreads, win rates, timing ratios, or strength statistics.

Passed (non-exhaustive): process exit **0**; **200** legal completed games (`playout` / `six_zeros`); **100** adjacent seat-swap pairs; seeds `20299575 + game_index // 2`; freeze/pin hashes including merge script `3f67e695…` and focused test `6ff85107…`; corrected helper only; helper trace **3247** rows, returncode 0, no watchdog/timeout, count equals Macondo decisions; `games_detail` **200/200** required Macondo BestPlay/context/helper/CPU keys; context_error only `""` or `context deadline exceeded`; BestPlay elapsed nonnegative and totals match by-decision sums; positive per-game wall totals; both arm decision-wall sums ≤ **36000** s (boolean only); panel elapsed ≤ **57600** s; no `--turn-jsonl-out`; no replacements. M-965 gates that were unverifiable due to dropped telemetry are **verifiable and passing** here.

Inferential strength/efficiency analysis remains **not started**. This appendix does **not** change registered hurdles. Seeds **20299575–20299674** stay `INVOKED_RETIRED` permanently. Keep M-963/M-964 traces unopened. Do **not** reopen M-965 artifacts for outcomes.

## Analysis appendix (2026-12-12; one-shot; criteria unchanged)

Authorized inferential analysis ran once after integrity **pass**. Runner `mitsake/scripts/m966_strength_analysis.py`. Artifacts `M-966_analysis.json` SHA-256 `ceac2366fe6a3e806ca7255cf6f80c0e72134eadc5286120359eec1224a0ee72` (**25631** bytes); `M-966_analysis.md` SHA-256 `2054080fec09c10fc35b5c6789a35ca50166ed05dd7d260d1a9e435b900d0288` (**3158** bytes). Results SHA-256 `5678cda1b32ef72394a71ab7165d95404c2a2b0e588cd50a25a59fe638ccee85` (**954627** bytes). M-965/M-963/M-964 outcome files were **not** opened.

**Primary strength (n=100 pair means, df=99):** mean `d̄` **−393.4**; two-sided 95% CI **[−406.91611653461496, −379.883883465385]**; one-sided 95% lower bound **−404.7102754917132**. Hurdle `d̄ ≥ +8` and one-sided LB `> 0`: **FAIL**.

**Co-primary wall efficiency:** geometric mean `r` **0.004652634559601911**; two-sided 95% CI **[0.004398345708065918, 0.004921625034045105]**; one-sided 95% upper bound **0.004876686747933199** `< 1.00`: **PASS**. Secondary CPU geo **0.009023678209722379**; one-sided UB **0.009318484164130244** (cannot pass efficiency).

**Descriptive:** game W-D-L **0–0–200**. Mitsake deadline overruns **0**. Macondo `context deadline exceeded` **2975**; BestPlay decisions `> 2500` ms **2489**.

**Decision:** **FAIL** (both hurdles required). Do **not** change champion defaults. Do **not** weaken gates. Do **not** retune on these seeds. **No** milestone commit. Next unused official seed **20299675**.
