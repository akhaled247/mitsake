# M-965 — unchanged M-964 freeze vs Macondo v0.13.9 SIMMING (fresh seeds)

**Status:** **INTEGRITY STOP / INSTRUMENTATION ONLY / NO STRENGTH INFERENCE** (2026-12-11). Official block **20299475–20299574** is `INVOKED_RETIRED` **permanently**. Outcome-blind audit `M-965_integrity_audit.json` overall **fail**: process exit **0**; **200** complete legal games; **100** seat-swap pairs; exact seeds; freeze/pins; helper trace **3343** rows clean; elapsed under cap; `games_detail` **0/200** Macondo BestPlay/context/helper/CPU rows because `merge_external_scores` dropped wrapper-attached fields. Strength analysis **not started**. **Not a candidate strength failure. Do not retry this block.** Live route is **M-966**.

**Class:** external strength **and** efficiency comparison of the **same opt-in M-964/M-963 engine candidate** against pinned Macondo v0.13.9 `SIMMING_BOT` using the **same corrected helper**. Not champion defaults. **No criteria changes** versus M-964 Stage B. This prereg does **not** authorize pre-result commits or champion promotion / default changes.

**Experiment ID:** `M-965` (exact-ID search of the live route files found no prior M-965 experiment).

M-964 Stage B is **retired as an integrity stop / execution interrupted** (seeds **20299375–20299474** `INVOKED_RETIRED` permanently; do not retry; helper trace unopened; **no inference**). This document newly preregisters **M-965**. Do not conflate the two. Do not write into partial M-964 result/trace paths.

## Why this candidate (unchanged package)

M-964 froze the eight M-963 engine files plus the corrected helper (`bestPlayTimeout` fractional 2.5s) and the adapter/validator that accepts empty `context_error` or exactly `context deadline exceeded`. Stage A **PASS** (seedless helper contract). Stage B was set `INVOKED_RETIRED` and then **interrupted at a session boundary**: process gone, `M-964_results.json` absent, partial `M-964_helper_trace.jsonl` present (**1045140** bytes, **unopened**), **no** exit code or result summary. **NO INFERENCE** from that stop.

M-965 copies **no new engine behavior**. It reuses the **exact** frozen candidate/helper/wrapper/assets after a MATCH re-hash, on a **fresh** official seed block, with the **same** strength and efficiency gates.

## Question (frozen; same as M-964 Stage B)

On the same host, lexicon, rules, one worker, and matched 2500 ms **per-decision wall ceilings**, is the **opt-in candidate**

`champion-guarded-legacy-depth1` **plus** `total_decision_deadline_ms=2500`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected** helper?

This measures the **capped candidate**, not un-capped champion defaults. Champion defaults remain `total_decision_deadline_ms=None`.

## Stage A — reuse of M-964 seedless helper contract (not strength)

**Do not re-run** the seedless helper diagnostic in this registration session. **Do not** consume official seeds. **Do not** open `M-964_helper_trace.jsonl` or `M-963_helper_trace.jsonl`.

Reuse is authorized **only** because this session re-hashed the freeze package and all helper/source/binary hashes **MATCH** the M-964 freeze, and `M-964_seedless_helper_diagnostic.json` is present with Stage A **PASS** fields.

| Item | Pin |
| --- | --- |
| Artifact | `ai-vault-scrabble/AI_Vault/experiments/M-964_seedless_helper_diagnostic.json` |
| Bytes | **333** |
| SHA-256 | `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7` |
| `returncode` | **0** |
| `classification` | `cap` |
| `bestplay_elapsed_ns` | **2553094800** (2.5530948 s; raw, not clipped) |
| `context_error_is_deadline` | **true** |
| `play_accepted` | **true** |
| `official_seed_used` | **false** |

This is **one-call seedless helper contract evidence**. It is **not** Macondo strength, spread, efficiency, or a game-level result. If a later session finds helper/source hash mismatch versus this freeze, **do not** reuse this JSON; fail closed and write a new Stage A under M-965 names.

## Candidate package (match arm)

Same knobs as M-964 / M-963:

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

Champion registry and SearchAgent defaults stay unchanged.

**Worktree / freeze.** `C:\GitHub\scrabble-wt-m964-helper-deadline`, branch `codex/m964-helper-deadline`, HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958`. Do **not** modify the eight frozen engine files or the helper/wrapper/adapter freeze. Interpreter: `C:\GitHub\scrabble\mitsake\.venv`.

**M-964 freeze manifest** SHA-256 `b6d023fa66e89085f6614ce1aa0040e9332461e5473af71cd23de42277a7012a`. **M-965 re-hash manifest** `ai-vault-scrabble/AI_Vault/experiments/M-965_candidate_freeze_manifest.json` SHA-256 `b6cbb1675e14457e3fa8b9e8ac94421e7c2517f2382b68144d203100e21623a2` (includes detached launcher pin; freeze-path hashes identical to M-964). Re-hash freeze paths immediately before the first match arm; mismatch is an integrity stop.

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
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` (fractional seconds **preserved** by `bestPlayTimeout`) |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (integrity only; **not** thinking time) |

No NWL23 cloud transfer. No NASPA contact.

Native `.pyd` SHA-256 `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549` (2979328 bytes).

## Matching, ceilings, and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge (legal moves only). **One search worker each.**

**Matched per-decision wall ceiling (2500 ms)** — a **cap**, not the efficiency endpoint:

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` (BestPlay context; corrected helper)
- Mitsake candidate: `--search-total-decision-deadline-ms 2500`

**Actual whole-game thinking time** is the sum of **engine decision walls** inside each completed game (`full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` from `bestplay_elapsed_ns`). Not the 2500 ms ceiling, not panel elapsed, not helper IPC `wall_seconds`, not watchdog. **Do not clip** BestPlay elapsed to the deadline.

`--search-warmup-native` required. No `--turn-jsonl-out`. No prefix peeking. Progress may show game index and seed only.

## Seeds (panel only; this session does not consume)

- **100** fresh clusters, **200** adjacent seat-swap games.
- Block **20299475–20299574 inclusive**.
- `--base-seed 20299475 --games 200 --seat-swap-pairs` (do not pass `--preserve-agent-racks`).
- Games `2k` and `2k+1` share seed `20299475+k`; `game_index` 0/1 assigns seats.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-11, docs only; no `--validate-only`; M-963 and M-964 helper traces skipped unopened):** BOM-aware parse of nonempty experiment `*.json` (**7329** files; **7320** objects; **1** zero-byte skip; **8** historical M-409/M-410/M-411 trailer files regex-scanned with **zero** seed hits) plus `docs/plan/benchmark-seeds.md`, vault/docs markdown, and `mitsake` `.py`. Word-boundary search of **20299475–20299574**. JSON seed hits **zero**. Lifecycle-table range overlap **none**. `TASK.md` / `AGENT_CURRENT.md` named **20299475** only as a next-unused pointer (not a registration; ignored, same rule as M-964). Adjacent M-964 `20299375–20299474` is `INVOKED_RETIRED` and is not overlapped.
- Registry row is **`RESERVED_NOT_INVOKED` now**. Re-hash freeze paths, then set **`INVOKED_RETIRED` immediately before the first match arm**. Never roll back after `INVOKED_RETIRED`.
- Never reuse M-964 `20299375–20299474`, M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`, or any `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` block.

## Integrity (complete gate; all required before inferential analysis)

Stop immediately, retire **the whole** reserved block as `INVOKED_RETIRED` or `RETIRED_STOP` (never roll back), and **do not** analyze outcomes if any of:

1. Candidate worktree / native `.pyd` / binary / **corrected M-964 helper** / KWG / KLV2 hash mismatch vs freeze; or flag passed on an unfrozen tree; or the M-963 truncated helper is used.
2. Wrong opponent, BotCode ≠ `SIMMING_BOT`, workers ≠ 1, lexicon ≠ NWL23, extra search flags, or **missing** `--search-total-decision-deadline-ms 2500`.
3. Constructor/runtime `ValueError` on the deadline flag (M-962 class of setup failure).
4. Fewer than 200 complete legal games or 100 seat-swap pairs; truncated; illegal move; helper timeout/watchdog; missing panel JSON or helper-trace JSONL; seed ≠ `20299475 + game_index // 2`.
5. Missing/nonfinite wall or CPU fields; `context_error` that is neither `""` nor exactly `context deadline exceeded`; helper returncode ≠ 0; helper-trace count ≠ Macondo decision count. Deadline-cap rows must keep **raw** nonnegative BestPlay elapsed (including 0).
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s **sum of actual engine decision walls** > **36000** s.
7. Any interim peek of spreads or ratios; any replacement game; writing into M-964 result/trace paths.

Deadline overrun, if present, is **reported**. It does not by itself pass or fail the efficiency co-primary.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Pairs `(2k, 2k+1)` for seed `s_k = 20299475 + k`, `k = 0…99`. Spread is Mitsake minus Macondo (`spread_search`).

**Primary strength.** Pair mean `d_k = (spread_0 + spread_1) / 2`. Report sample mean `d̄` (n=100), two-sided 95% Student-t CI (df=99), and one-sided 95% lower bound `d̄ - t_{0.95,99} SE(d)`.

**Strength hurdle (both required; same as M-964):** `d̄ ≥ +8` points/game **and** one-sided 95% lower bound `> 0`.

**Co-primary efficiency (wall).** Per game `T^M_g` = `full_decision_wall_ms_total / 1000`; `T^O_g` = `macondo_bestplay_wall_ms_total / 1000` (BestPlay, **not** helper `wall_seconds`). Zero/non-positive totals fail integrity.

`r_k = exp( 0.5 (log(T^M_{2k}/T^O_{2k}) + log(T^M_{2k+1}/T^O_{2k+1})) )`

Geometric mean of `{r_k}` and one-sided 95% upper bound on the log-t scale (df=99).

**Efficiency hurdle (same as M-964):** one-sided 95% upper bound **< 1.00**.

**Secondary CPU:** same geometric ratio on per-game process CPU. Cannot pass the efficiency co-primary.

## Decision rule

| Result | Action |
| --- | --- |
| Helper/source hash mismatch vs freeze | Do **not** start the panel. Do **not** reuse M-964 Stage A JSON. No outcome inference. Official block stays `RESERVED_NOT_INVOKED` unless a later authorized match arm is separately started (then `INVOKED_RETIRED` before that arm). |
| Both hurdles pass, integrity complete | Record as a **measured rung clear of this opt-in capped candidate** vs this pinned SIMMING package **with the corrected helper**. **Do not** change champion defaults. After complete integrity and route-required correctness, make the explicit scoped milestone commit of cycle-owned source and evidence per root `AGENTS.md`. Champion promotion remains separately governed by adoption criteria. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **INCONCLUSIVE** or **FAIL** as registered. **Do not** weaken gates. Keep LOOP **ACTIVE**. Do not retune on these seeds. **No** milestone commit. |
| Integrity stop | Retire the block. No outcome inference. |

Not `champion-promotion`. ENABLE ladder clears do not transfer.

## Artifacts (M-965 names only)

| Path | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-965_unchanged_m964_freeze_macondo_preregistration.md` | this freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-965_candidate_freeze_manifest.json` | re-hash record of the unchanged M-964 package **plus launcher pin**; SHA-256 `b6cbb1675e14457e3fa8b9e8ac94421e7c2517f2382b68144d203100e21623a2` |
| `ai-vault-scrabble/AI_Vault/experiments/M-965_launch.ps1` | detached Stage B launcher; SHA-256 `ef305e118be85550974516f503ed5e5360cc1135268347b20b22ee30282d3d52`; **6205** bytes |
| `docs/plan/benchmark-seeds.md` | **20299475–20299574** `RESERVED_NOT_INVOKED` until re-hash + `INVOKED_RETIRED` |
| `…/M-964_seedless_helper_diagnostic.json` | cited Stage A contract evidence (do not overwrite) |
| `…/M-965_results.json` | panel JSON **after** a complete authorized panel only |
| `…/M-965_helper_trace.jsonl` | helper IPC / CPU / watchdog (not BestPlay wall); **do not** append to `M-964_helper_trace.jsonl` |
| `…/M-965_panel_stdout.log` / `M-965_panel_stderr.log` | captured child stdout/stderr; launcher must not print these to the terminal |
| `…/M-965_process_status.json` | compact process status **after** the panel exits (exit code, UTC start/end, output-exists booleans; no scores/spreads/timing metrics) |
| `…/M-965_analysis.md` / `.json` | one-shot analysis after complete gate |

Do **not** write turn JSONL. Do **not** open `M-964_helper_trace.jsonl` or `M-963_helper_trace.jsonl`. Do **not** overwrite M-964 files.

## Panel invocation (do not run until re-hash + seed `INVOKED_RETIRED`)

PowerShell. Candidate worktree + main `.venv`. Worktree wrapper (not the root dirty wrapper). Corrected helper. `--search-total-decision-deadline-ms 2500`. No `--turn-jsonl-out`. 200 games, base seed **20299475**. Output names **M-965**.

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
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = "$root\ai-vault-scrabble\AI_Vault\experiments\M-965_helper_trace.jsonl"
$env:EX043_OPPONENT_VERSION = "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT"
$env:PYTHONPATH = "$repo\mitsake"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

& $py "$repo\mitsake\scripts\m962_outcome_blind_panel.py" `
  --isolated-worktree $repo `
  --experiment-id M-965 `
  --base-seed 20299475 `
  --games 200 `
  --seat-swap-pairs `
  --macondo-opponent macondo-elite `
  --macondo-dir "$root\.tools\macondo-v0.13.9-localdata" `
  --lexicon lexicons\nwl23.txt `
  --search-total-decision-deadline-ms 2500 `
  --search-warmup-native `
  --json-out "$root\ai-vault-scrabble\AI_Vault\experiments\M-965_results.json"
```

Seeds **20299475–20299574** stay `RESERVED_NOT_INVOKED` until that re-hash, then `INVOKED_RETIRED` **before** the first arm. Never roll back. The launcher **does not** mutate the seed registry; the director performs `INVOKED_RETIRED` immediately before starting it. This registration session does **not** run the command, the launcher, the helper, or the panel.

### Detached launcher (do not run in this session)

Exact launcher path: `C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-965_launch.ps1`

SHA-256 `ef305e118be85550974516f503ed5e5360cc1135268347b20b22ee30282d3d52` (**6205** bytes). The script runs the Stage B Python command **once** (no retries) with the env/args above, refuses if `M-965_results.json` / `M-965_helper_trace.jsonl` / `M-965_process_status.json` / `M-965_panel_stdout.log` / `M-965_panel_stderr.log` already exist, captures all child stdout/stderr to those log files without displaying them, writes `M-965_process_status.json` only after the panel exits, and exits with the panel exit code.

Exact detached `Start-Process` (director only, after freeze-path re-hash and seed `INVOKED_RETIRED`; **not** invoked here):

```powershell
Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -WorkingDirectory 'C:\GitHub\scrabble' -WindowStyle Hidden -ArgumentList @('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File','C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\M-965_launch.ps1')
```

Do **not** add `RedirectStandardOutput` / `RedirectStandardError` to this `Start-Process`: those handles would create files before the launcher preflight. Child stdio capture is inside `M-965_launch.ps1`. Hidden window; no helper/game output to a terminal.

## Explicit non-claims

- Not a measurement of un-capped champion defaults.
- Not a default-depth, default-deadline, or worker-count promotion.
- M-962, M-963, and interrupted M-964 Stage B produced **no** strength or efficiency evidence.
- Reused M-964 Stage A closes only the **seedless helper contract** hypothesis. It is **not** a Macondo strength or efficiency result and does **not** start this panel.
- Heuristic `score_rate` / `Moves/Sec` are not this court.
- Per-decision 2500 ms is not game-total thinking time.
- Helper watchdog / IPC wall is not Macondo BestPlay thinking time.
- Pre-result commits and champion-registry / default edits are out of scope.
- Do not infer anything from the unopened M-964 helper trace.

## Disposition (2026-12-11; instrumentation integrity stop)

Authorized M-965 panel ran once. Verified audit: `ai-vault-scrabble/AI_Vault/experiments/M-965_integrity_audit.json` (`INTEGRITY_ONLY`; `strength_analysis` `not_started`; `overall` `fail`). Passed completeness/legal/seed/freeze/helper-structure/elapsed gates listed in that audit. Failed `persisted_macondo_bestplay_and_cpu_fields` (`0/200` rows). Unverifiable on this artifact because fields were dropped: `context_error_allowed_values_only`, `bestplay_elapsed_nonnegative_unclipped`, `positive_whole_game_macondo_wall_totals`, `helper_trace_count_equals_macondo_decisions`, `macondo_arm_decision_wall_le_36000s`. **No scores, spreads, ratios, or strength verdict.** Seeds **20299475–20299574** remain `INVOKED_RETIRED` permanently. Do not open `M-965_results.json`, panel logs, or `M-965_helper_trace.jsonl`. Next registered comparison is **M-966** on **20299575–20299674** (`RESERVED_NOT_INVOKED`) with telemetry persistence fixed and **unchanged** strength/efficiency gates.
