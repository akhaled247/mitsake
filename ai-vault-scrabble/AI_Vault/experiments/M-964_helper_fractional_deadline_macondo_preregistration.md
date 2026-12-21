# M-964 — corrected helper fractional deadline + opt-in depth-1 candidate vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-11. **Implementation freeze recorded 2026-12-11.** **Stage A PASS** 2026-12-11 (seedless helper contract only). Stage B **INTEGRITY STOP / EXECUTION INTERRUPTED** 2026-12-11 (session boundary; process gone; **no** `M-964_results.json`; partial helper trace present, **unopened**; **no** exit code or result summary). Official block **20299375–20299474** is `INVOKED_RETIRED` **permanently**. **No inference.** Never reuse this block. See appendix **Execution interrupted**. Live next route is **M-965**. LOOP **ACTIVE**.

**Class:** (1) seedless sanitized helper **contract diagnostic**, then (2) **conditional** external strength **and** efficiency comparison of the same **opt-in M-963 engine candidate** against pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected** helper. Not champion defaults. This prereg does **not** authorize pre-result commits or champion promotion / default changes.

**Experiment ID:** `M-964` (exact-ID search of the live route files found no prior M-964 experiment).

M-963 is **retired as an integrity stop** (seeds **20299275–20299374** `INVOKED_RETIRED` permanently; do not retry). This document newly preregisters **M-964**. Do not conflate the two.

## Why this candidate (source facts; M-963 stop)

M-963 froze opt-in `total_decision_deadline_ms=2500` at champion `rollout_depth=1` and invoked one authorized panel. Freeze-path re-hash matched. Wrapper raised `M962IntegrityError: Macondo context_error is not empty at decision 0`. Exit **1** after **36617** ms. `M-963_results.json` absent. Helper trace present (**8491** bytes; **retain unopened**). **No valid game-level result. No inference.**

**Exact live M-963 `context_error` string remains unobserved** because that trace is unopened. Diagnosis below is from **source**, not from the live helper record.

**Source diagnosis (helper duration truncation).** Pinned helper `mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/main.go` converted `MACONDO_BOT_DECISION_TIMEOUT_SEC` with `time.Duration(maxTime)*time.Second`. For `maxTime=2.5` that is `time.Duration(2.5)==2` times one second, so the BestPlay context is **2s**, not **2.5s**. Unit test `TestBestPlayTimeoutHonorsFractionalSeconds` records the truncated value as `2s` vs the intended `2500*time.Millisecond`.

**Source diagnosis (validator).** The M-963 wrapper (`attach_and_validate_game_telemetry`) rejected **any** nonempty `context_error`, including the stock Go string `context deadline exceeded`. The adapter now classifies only that exact string as a deadline cap (`classify_macondo_helper_deadline_contract`); any other nonempty string still fails. Actual BestPlay elapsed is **not** clipped.

M-964 therefore:

1. Copies the **eight frozen M-963 engine source/test files verbatim** (hash-matched to `M-963_candidate_freeze_manifest.json`). Those files are **not** modified.
2. Keeps the already-tested helper fractional-duration fix (`bestPlayTimeout`), outcome-blind wrapper acceptance of empty **or** exact `context deadline exceeded` with a valid helper call/record, and adapter classifier. **These are the only new behaviors.**
3. Builds a **distinct** corrected helper exe (does not overwrite the M-963 pin).

## Question (frozen)

**Stage A (required first; seedless).** On a single sanitized helper call with the corrected exe, synthetic empty-board NWL23 CGP, `SIMMING_BOT`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`, and **no** official seed: does the helper return a contract-valid BestPlay (criteria below)?

**Stage B (conditional; only if Stage A passes).** On the same host, lexicon, rules, one worker, and matched 2500 ms **per-decision wall ceilings**, is the **opt-in candidate**

`champion-guarded-legacy-depth1` **plus** `total_decision_deadline_ms=2500`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT` using the **corrected** helper?

This measures the **capped candidate**, not un-capped champion defaults. Champion defaults remain `total_decision_deadline_ms=None`.

## Stage A — seedless sanitized helper diagnostic (do not run in the freeze session)

**Does not consume official seeds.** Do **not** set `MACONDO_BOT_SEED` / `MACONDO_BOT_MASTER_SEED`. Do **not** write or open `M-963_helper_trace.jsonl`.

**Synthetic CGP (local fixture; empty board, one legal opening rack).** From `mitsake/scripts/m776_seedless_preflight.py` (NWL23 empty board):

`15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 HAAELRN/ 0/0 0 lex NWL23; ld english;`

(`validate_macondo_cgp_all_bots.py` uses the same empty board with ENABLE1; this route uses the NWL23 line above.)

**Success iff all of:**

1. Helper `returncode == 0`.
2. Adapter accepts a valid `PLAY` (`_plays_from_helper_stdout` / `classify_macondo_helper_deadline_contract` does not raise `missing PLAY`).
3. `bestplay_elapsed_ns` is a finite nonnegative integer.
4. `context_error` is `""` **or** exactly `context deadline exceeded`.
5. Process stdout of the diagnostic prints **no** PLAY text and **no** score.

Fail closed on watchdog timeout, nonzero exit, unexpected `context_error`, missing/invalid PLAY, missing/nonfinite elapsed, or PLAY/score leaked to diagnostic stdout.

**Exact later command (PowerShell; do not run until a later authorized session).** Candidate worktree modules + main `.venv`. Corrected helper. No official seed.

```powershell
$repo = "C:\GitHub\scrabble-wt-m964-helper-deadline"
$root = "C:\GitHub\scrabble"
$py = "C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe"
$env:PYO3_PYTHON = $py
$env:PYTHONPATH = "$repo\mitsake"
$env:MACONDO_BOT_SIM_THREADS = "1"
$env:GOMAXPROCS = "1"
$env:MACONDO_BOT_DECISION_TIMEOUT_SEC = "2.5"
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = "600"
$env:MACONDO_DEFAULT_LEXICON = "NWL23"
$env:MACONDO_DIR = "$root\.tools\macondo-v0.13.9-localdata"
$env:MACONDO_DATA_PATH = "$root\.tools\macondo-v0.13.9-localdata\data"
$env:MACONDO_CGP_BOT_EXE = "$root\.tools\macondo-cgp-bot-v0.13.9-context-bound-m964.exe"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_TRACE_JSONL -ErrorAction SilentlyContinue

$diag = "$root\ai-vault-scrabble\AI_Vault\experiments\M-964_seedless_helper_diagnostic.json"
if (Test-Path $diag) { throw "refusing to overwrite $diag" }

& $py -c @"
from pathlib import Path
import json, os, subprocess, sys, tempfile, time
sys.path.insert(0, r'$repo\mitsake')
from scrabble_engine.macondo_client import (
    classify_macondo_helper_deadline_contract,
    parse_macondo_bestplay_metrics,
)
CGP = '15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 HAAELRN/ 0/0 0 lex NWL23; ld english;'
exe = os.environ['MACONDO_CGP_BOT_EXE']
data = os.environ['MACONDO_DIR']
out = Path(r'$diag')
with tempfile.NamedTemporaryFile('w', delete=False, suffix='.cgp', encoding='utf-8') as handle:
    handle.write(CGP)
    cgp_path = handle.name
env = os.environ.copy()
env['CGP_FILE'] = cgp_path
env['MACONDO_BOT_CODE'] = 'SIMMING_BOT'
env['MACONDO_BOT_BESTPLAY_METRICS_JSON'] = '1'
try:
    started = time.perf_counter()
    result = subprocess.run([exe], cwd=data, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60.0)
    wall = time.perf_counter() - started
finally:
    Path(cgp_path).unlink(missing_ok=True)
stdout = result.stdout or ''
kind = classify_macondo_helper_deadline_contract(returncode=result.returncode, stdout=stdout, timed_out=False, cpu_limit_fired=False)
metrics = parse_macondo_bestplay_metrics(stdout)
ctx = metrics['context_error']
if ctx not in ('', 'context deadline exceeded'):
    raise SystemExit('unexpected context_error class')
payload = {
    'experiment_id': 'M-964',
    'stage': 'seedless_helper_diagnostic',
    'returncode': result.returncode,
    'classification': kind,
    'bestplay_elapsed_ns': metrics['bestplay_elapsed_ns'],
    'context_error_empty': ctx == '',
    'context_error_is_deadline': ctx == 'context deadline exceeded',
    'play_accepted': True,
    'call_wall_seconds': wall,
    'official_seed_used': False,
}
out.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: payload[k] for k in ('experiment_id','stage','returncode','classification','bestplay_elapsed_ns','context_error_empty','context_error_is_deadline','play_accepted','official_seed_used')}))
"@
```

Diagnostic stdout must remain the compact JSON object above (no PLAY/score keys). Helper child stdout is captured, not printed.

**Stage B is unauthorized unless Stage A succeeds** and freeze-path re-hash still matches.

## Candidate package (Stage B match arm)

Same knobs as M-963:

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

## Opponent pin

Re-hash immediately before any future invocation; mismatch stops without invoking seeds.

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`SIMMING_BOT`) |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` SHA-256 `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` |
| Helper (M-964 corrected) | `.tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` (29042688 bytes) |
| M-963 helper (do not use) | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` SHA-256 `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` |
| Go module | `github.com/domino14/macondo` v0.13.9 `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| `MACONDO_DIR` / `MACONDO_DATA_PATH` | install root / `data` child (not equal) |
| NWL23.kwg | SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| SIM threads | **1** (`MACONDO_BOT_SIM_THREADS=1`, `GOMAXPROCS=1`) |
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` (fractional seconds **preserved** by `bestPlayTimeout`) |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (integrity only; **not** thinking time) |

No NWL23 cloud transfer. No NASPA contact.

## Matching, ceilings, and time accounting (Stage B)

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge (legal moves only). **One search worker each.**

**Matched per-decision wall ceiling (2500 ms)** — a **cap**, not the efficiency endpoint:

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` (BestPlay context; corrected helper)
- Mitsake candidate: `--search-total-decision-deadline-ms 2500`

**Actual whole-game thinking time** is the sum of **engine decision walls** inside each completed game (`full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` from `bestplay_elapsed_ns`). Not the 2500 ms ceiling, not panel elapsed, not helper IPC `wall_seconds`, not watchdog. **Do not clip** BestPlay elapsed to the deadline.

`--search-warmup-native` required. No `--turn-jsonl-out`. No prefix peeking. Progress may show game index and seed only.

## Seeds (Stage B only)

- **100** fresh clusters, **200** adjacent seat-swap games.
- Block **20299375–20299474 inclusive**.
- `--base-seed 20299375 --games 200 --seat-swap-pairs` (do not pass `--preserve-agent-racks`).
- Games `2k` and `2k+1` share seed `20299375+k`; `game_index` 0/1 assigns seats.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-11, docs only; no `--validate-only`; M-963 helper trace skipped unopened):** BOM-aware parse of nonempty experiment `*.json` (**7326** objects, **0** parse failures, **1** zero-byte skip) plus `docs/plan/benchmark-seeds.md` and experiment `.md`/`.txt`. Word-boundary search of **20299375–20299474**. **Zero hits.** `TASK.md` / `AGENT_CURRENT.md` / `RESEARCH_LOG.md` historically named **20299375** only as a next-unused pointer (not a registration; ignored, same rule as M-963). Adjacent M-963 `20299275–20299374` is `INVOKED_RETIRED` and is not overlapped.
- Registry row is **`RESERVED_NOT_INVOKED` now**. Re-hash freeze paths, then set **`INVOKED_RETIRED` immediately before the first match arm**. Stage A does **not** consume this block. Never roll back after `INVOKED_RETIRED`.
- Never reuse M-963 `20299275–20299374`, M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`, or any `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` block.

## Integrity (Stage B complete gate; all required before inferential analysis)

Stop immediately, retire **the whole** reserved block as `INVOKED_RETIRED` or `RETIRED_STOP` (never roll back), and **do not** analyze outcomes if any of:

1. Candidate worktree / native `.pyd` / binary / **M-964 helper** / KWG / KLV2 hash mismatch vs freeze; or flag passed on an unfrozen tree; or the M-963 truncated helper is used.
2. Wrong opponent, BotCode ≠ `SIMMING_BOT`, workers ≠ 1, lexicon ≠ NWL23, extra search flags, or **missing** `--search-total-decision-deadline-ms 2500`.
3. Constructor/runtime `ValueError` on the deadline flag (M-962 class of setup failure).
4. Fewer than 200 complete legal games or 100 seat-swap pairs; truncated; illegal move; helper timeout/watchdog; missing panel JSON or helper-trace JSONL; seed ≠ `20299375 + game_index // 2`.
5. Missing/nonfinite wall or CPU fields; `context_error` that is neither `""` nor exactly `context deadline exceeded`; helper returncode ≠ 0; helper-trace count ≠ Macondo decision count. Deadline-cap rows must keep **raw** nonnegative BestPlay elapsed (including 0).
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s **sum of actual engine decision walls** > **36000** s.
7. Any interim peek of spreads or ratios; any replacement game; diagnostic stdout PLAY/score leak on Stage A.

Deadline overrun, if present, is **reported**. It does not by itself pass or fail the efficiency co-primary.

## Analysis freeze (Stage B; one-shot; after 100/100 integrity-passed pairs only)

Pairs `(2k, 2k+1)` for seed `s_k = 20299375 + k`, `k = 0…99`. Spread is Mitsake minus Macondo (`spread_search`).

**Primary strength.** Pair mean `d_k = (spread_0 + spread_1) / 2`. Report sample mean `d̄` (n=100), two-sided 95% Student-t CI (df=99), and one-sided 95% lower bound `d̄ - t_{0.95,99} SE(d)`.

**Strength hurdle (both required; same as M-963):** `d̄ ≥ +8` points/game **and** one-sided 95% lower bound `> 0`.

**Co-primary efficiency (wall).** Per game `T^M_g` = `full_decision_wall_ms_total / 1000`; `T^O_g` = `macondo_bestplay_wall_ms_total / 1000` (BestPlay, **not** helper `wall_seconds`). Zero/non-positive totals fail integrity.

`r_k = exp( 0.5 (log(T^M_{2k}/T^O_{2k}) + log(T^M_{2k+1}/T^O_{2k+1})) )`

Geometric mean of `{r_k}` and one-sided 95% upper bound on the log-t scale (df=99).

**Efficiency hurdle (same as M-963):** one-sided 95% upper bound **< 1.00**.

**Secondary CPU:** same geometric ratio on per-game process CPU. Cannot pass the efficiency co-primary.

## Decision rule

| Result | Action |
| --- | --- |
| Stage A fail | Do **not** start Stage B. Record diagnostic JSON. No outcome inference. Official block stays `RESERVED_NOT_INVOKED` unless a later authorized match arm is separately started (then `INVOKED_RETIRED` before that arm). |
| Stage B both hurdles pass, integrity complete | Record as a **measured rung clear of this opt-in capped candidate** vs this pinned SIMMING package **with the corrected helper**. **Do not** change champion defaults. After complete integrity and route-required correctness, make the explicit scoped milestone commit of cycle-owned source and evidence per root `AGENTS.md`. Champion promotion remains separately governed by adoption criteria. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **INCONCLUSIVE** or **FAIL** as registered. **Do not** weaken gates. Keep LOOP **ACTIVE**. Do not retune on these seeds. **No** milestone commit. |
| Integrity stop | Retire the block. No outcome inference. |

Not `champion-promotion`. ENABLE ladder clears do not transfer.

## Artifacts

| Path | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-964_helper_fractional_deadline_macondo_preregistration.md` | this freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-964_candidate_freeze_manifest.json` | pre-invocation source / `.pyd` / helper / wrapper freeze |
| `docs/plan/benchmark-seeds.md` | **20299375–20299474** `INVOKED_RETIRED` permanently (Stage B interrupted; never roll back) |
| `…/M-964_seedless_helper_diagnostic.json` | Stage A sanitized result **after** authorized diagnostic only |
| `…/M-964_results.json` | Stage B panel JSON **after** a complete authorized panel only |
| `…/M-964_helper_trace.jsonl` | Stage B helper IPC / CPU / watchdog (not BestPlay wall) |
| `…/M-964_analysis.md` / `.json` | one-shot analysis after complete Stage B gate |

Do **not** write turn JSONL. Do **not** open `M-963_helper_trace.jsonl`.

## Pre-result implementation freeze (2026-12-11; **before** any helper invocation or match)

This section records a **pre-invocation freeze**. It does **not** change hypotheses, gates, seeds, champion defaults, or add any outcome. No match, helper, benchmark, or seed-lifecycle transition to `INVOKED_RETIRED` ran in this freeze session.

**Worktree.** `C:\GitHub\scrabble-wt-m964-helper-deadline`, branch `codex/m964-helper-deadline`, baseline / `HEAD` `cf6cd80f7ba9545256b1a399a4bfde6c51121958`. Candidate sources are dirty (uncommitted) on that HEAD. Interpreter: main checkout `C:\GitHub\scrabble\mitsake\.venv`. Root worktree and `C:\GitHub\scrabble-wt-m963-depth1-deadline` preserved.

**Manifest.** `ai-vault-scrabble/AI_Vault/experiments/M-964_candidate_freeze_manifest.json` SHA-256 `b6d023fa66e89085f6614ce1aa0040e9332461e5473af71cd23de42277a7012a` (8201 bytes at freeze write). Re-hash that file immediately before Stage A and before the first Stage B arm; mismatch is an integrity stop.

**M-963 engine files (verbatim copy; hash-matched to M-963 freeze):**

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `mitsake/scrabble_engine/agents.py` | 183453 | `59f48978265faf5e0c64358e7064df5913c75d83332d63f8dcef02265a9c200e` |
| `mitsake/scrabble_engine/moves.py` | 16784 | `029831195b77cceb00fa6182d26f9e7cc25b8afc2d0d2cf5768262a80340957b` |
| `mitsake/scrabble_engine/native_bridge.py` | 81109 | `9a139c157cd60642534c5ba8cb7f077732b7151f6e99fb189a54ca4010ac1238` |
| `mitsake/scrabble_engine/search_stats.py` | 20162 | `9379c9aa7020495acaba9fba424350d3464f729ebc56908288ecaec04eceeaa6` |
| `mitsake/scrabble_native/src/lib.rs` | 154068 | `6351b9b13e6335b7076288b90a42cf8104e58e1eda32092c037d8b09b9a23b87` |
| `mitsake/scrabble_native/src/search.rs` | 484147 | `f5ad653279c2a86bcea94791ccb06f365a9bcab0fdbe21905b0c924c8080136d` |
| `mitsake/tests/test_depth2_rollout.py` | 87107 | `f74b972f17c108407a91c22cd152d2034d6cc3f868f95fc979d94cf80d6eb9f0` |
| `mitsake/tests/test_m963_depth1_total_decision_deadline.py` (untracked) | 13497 | `a25b9cb4fbc38a7f5db61e17320af3c843364b8968917356d5a155d80aae46e7` |

**M-964 helper / wrapper / adapter (only new behavior):**

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/main.go` | 11270 | `ec88ff10732365be75843dc3531c6b3988ba36980a2402957feb97af0c89fea5` |
| `mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound/main_test.go` | 3759 | `fa4d200fd22458ae85f04221c61d5f97a7c80e92a8339be78a6a7bb7f992d856` |
| `mitsake/scripts/m962_outcome_blind_panel.py` | 24364 | `01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a` |
| `mitsake/tests/test_m962_outcome_blind_panel.py` | 14394 | `a8c7706d811439698d5dfb27fcaf4288215a805a9218b06794e2496d28bdcfbb` |
| `mitsake/scrabble_engine/macondo_client.py` | 26306 | `65478bc25924323d508be74a3afaf351ae3580177690c4cf2d1c8a2112329dc9` |
| `mitsake/tests/test_macondo_bestplay_wall.py` | 10844 | `9158b64113481d028832856b4474293e3aeb23e858ec3130682832592b9b7b0d` |

**Compiled interpreter `.pyd`.** `C:\GitHub\scrabble\mitsake\.venv\Lib\site-packages\scrabble_native\scrabble_native.cp313-win_amd64.pyd` SHA-256 `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549` (2979328 bytes). Built this session from the M-964 worktree with `python -m maturin develop --release` (`VIRTUAL_ENV` + `PYO3_PYTHON` = main `.venv`). Re-hash immediately before Stage A / first arm.

**Corrected helper exe.** `C:\GitHub\scrabble\.tools\macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54` (29042688 bytes). Distinct from the M-963 pin.

**Targeted tests (rerun this freeze session).** Cwd worktree `mitsake/`; interpreter main `.venv`; `PYTHONPATH` = worktree `mitsake`.

M-963 candidate command:

`python -m pytest tests\test_m963_depth1_total_decision_deadline.py tests\test_depth2_rollout.py tests\test_moves.py tests\test_agents.py --override-ini addopts= -q --tb=line`

Result **146 passed in 11.47s**, exit 0.

Helper Go: `go test -count=1 -v .` in `mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound` — **PASS**, 6 named tests including `TestBestPlayTimeoutHonorsFractionalSeconds`, **0.220s**, exit 0. No lexicon helper execution.

Wrapper/adapter:

`python -m pytest tests\test_m962_outcome_blind_panel.py tests\test_macondo_bestplay_wall.py --override-ini addopts= -q --tb=line`

Result **46 passed in 0.43s**, exit 0.

No full suite. No games. No helper execution against a CGP.

**Prereg-relevant implementation limit (truthful).** Same as M-963: match backend is **Rust**. Python exact endgame fails closed (unbounded). Rust exact uses remaining full-decision budget. Helper fractional timeout is unit-tested; live 2.5s wall vs Macondo is **not** measured until Stage A.

## Stage B invocation (do not run until Stage A PASS + re-hash + seed `INVOKED_RETIRED`)

PowerShell. Candidate worktree + main `.venv`. Worktree wrapper (not the root dirty wrapper). Corrected helper. `--search-total-decision-deadline-ms 2500`. No `--turn-jsonl-out`. 200 games, base seed **20299375**. Output names **M-964**.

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
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = "$root\ai-vault-scrabble\AI_Vault\experiments\M-964_helper_trace.jsonl"
$env:EX043_OPPONENT_VERSION = "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT"
$env:PYTHONPATH = "$repo\mitsake"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

& $py "$repo\mitsake\scripts\m962_outcome_blind_panel.py" `
  --isolated-worktree $repo `
  --experiment-id M-964 `
  --base-seed 20299375 `
  --games 200 `
  --seat-swap-pairs `
  --macondo-opponent macondo-elite `
  --macondo-dir "$root\.tools\macondo-v0.13.9-localdata" `
  --lexicon lexicons\nwl23.txt `
  --search-total-decision-deadline-ms 2500 `
  --search-warmup-native `
  --json-out "$root\ai-vault-scrabble\AI_Vault\experiments\M-964_results.json"
```

Seeds **20299375–20299474** stay `RESERVED_NOT_INVOKED` until that Stage B re-hash, then `INVOKED_RETIRED` **before** the first arm. Never roll back.

## Explicit non-claims

- Not a measurement of un-capped champion defaults.
- Not a default-depth, default-deadline, or worker-count promotion.
- M-963 produced **no** strength or efficiency evidence. Its live `context_error` text is **unobserved**.
- Stage A closes only the **seedless helper contract** hypothesis. It is **not** a Macondo strength or efficiency result and does **not** start Stage B.
- Heuristic `score_rate` / `Moves/Sec` are not this court.
- Per-decision 2500 ms is not game-total thinking time.
- Helper watchdog / IPC wall is not Macondo BestPlay thinking time.
- Pre-result commits and champion-registry / default edits are out of scope.

## Stage A result (2026-12-11; seedless helper contract only)

Authorized Stage A ran once. **PASS.** Scope: **one** seedless empty-board helper call contract. **No** Macondo strength, spread, efficiency, or game-level inference. **No** Stage B invocation. Official seeds **20299375–20299474** remain `RESERVED_NOT_INVOKED`. `M-963_helper_trace.jsonl` remains unopened.

**Provenance.** Sanitized diagnostic stdout only (compact JSON object; **no** PLAY text, **no** score). Output artifact `ai-vault-scrabble/AI_Vault/experiments/M-964_seedless_helper_diagnostic.json` (**333** bytes). Helper pin from freeze manifest: `.tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe` SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`.

**Recorded metrics (raw; do not clip BestPlay elapsed):**

| Field | Value |
| --- | --- |
| `returncode` | **0** |
| `classification` | `cap` |
| `bestplay_elapsed_ns` | **2553094800** (2.5530948 s; raw, not clipped) |
| `context_error_is_deadline` | **true** (`context_error` exactly `context deadline exceeded`; `context_error_empty` false) |
| `play_accepted` | **true** |
| `official_seed_used` | **false** |
| `call_wall_seconds` | 2.70635840005707 (IPC/process wall; **not** BestPlay thinking time) |

**Prereg Stage A gates:** (1) returncode 0 **PASS**; (2) valid PLAY accepted **PASS**; (3) finite nonnegative `bestplay_elapsed_ns` **PASS**; (4) `context_error` empty or exactly `context deadline exceeded` **PASS**; (5) diagnostic stdout has no PLAY/score **PASS**.

Stage B remains unauthorized until freeze-path **re-hash** still matches **and** the seed row is set `INVOKED_RETIRED` immediately before the first match arm. This section does **not** record any Stage B result.

## Appendix: Execution interrupted (2026-12-11)

This appendix records an **INTEGRITY STOP / EXECUTION INTERRUPTED**. It does **not** change the frozen question, gates, analysis, or seed identities. **NO INFERENCE.** Do **not** treat this as FAIL/INCONCLUSIVE on spread or wall. Do **not** guess completed-game count, wall, CPU, helper `context_error` text, or cause. Do **not** open `M-964_helper_trace.jsonl`.

**Observed after the session boundary (filesystem / process table only):**

| Check | Record |
| --- | --- |
| M-964 / panel / helper / `run_strength_panel` / `m962_outcome_blind_panel` / corrected helper `.exe` live process | **none** (CIM `Win32_Process`; this docs session’s agent/PowerShell only) |
| `ai-vault-scrabble/AI_Vault/experiments/M-964_results.json` | **absent** |
| `ai-vault-scrabble/AI_Vault/experiments/M-964_helper_trace.jsonl` | **present**, **1045140** bytes, last write 2026-12-11 17:49:35 local; **retain unopened** (do not read, hash, or analyze contents) |
| Exit code / result summary / panel stdout | **none recorded** |
| Official seeds **20299375–20299474** lifecycle table | **`INVOKED_RETIRED`** (set before the Stage B arm; never roll back) |
| Stage A JSON | still present; **333** bytes; not a Stage B result |

**No valid game-level result.** There is **no** complete panel JSON, **no** recorded exit code, and **no** authorized outcome summary. This stop does **not** demonstrate a helper, wrapper, engine, or Macondo cause. Do **not** retry this invocation or this seed block.

**Freeze-path re-hash this closeout session (unchanged; mismatch would have been a separate integrity stop):** M-964 freeze manifest SHA-256 `b6d023fa66e89085f6614ce1aa0040e9332461e5473af71cd23de42277a7012a`; worktree `C:\GitHub\scrabble-wt-m964-helper-deadline` HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958` (`codex/m964-helper-deadline`); all eight M-963 engine files, helper/wrapper/adapter files, native `.pyd` `99b67a799e190d6d83f1275b7e9a576369bff608dde43955b14e66d21cecc549`, corrected helper `.exe` `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`, Macondo `macondo.exe` / NWL23 KWG / KLV2 pins **MATCH**. Stage A JSON SHA-256 `05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7`. `M-963_helper_trace.jsonl` remains unopened (**8491** bytes).

**Next (not a retry).** Fresh preregistration **M-965** on a **new** unused official block, same unchanged frozen candidate/helper/wrapper/assets, same strength/efficiency gates. Do **not** reuse **20299375–20299474**. Keep this helper trace unopened. No commit in the closeout session.
