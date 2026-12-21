# M-962 — external baseline: tracked champion defaults vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-11; measurement-protocol amendment 2026-12-11 **before invocation**; pre-result field-location correction 2026-12-11 **before invocation**; pre-result execution-preflight correction 2026-12-11 **before invocation**. **Not invoked.** Seeds remain `RESERVED_NOT_INVOKED`. No games, matches, helpers, benchmarks, or seed-validation tools were run for this registration, amendment, or correction.

**Later execution stop (2026-12-11):** see the appendix **Execution stop** below. That note does **not** rewrite gates, metrics, or hypothesis. It records a pre-first-game setup failure. Block **20299175–20299274** is `INVOKED_RETIRED` permanently. **No strength or efficiency verdict.**

**Class:** external strength **and** efficiency **baseline assessment** of the current tracked champion package. **Not** a candidate comparison. **Not** a champion-default change. **Not** a promotion of new SearchAgent kwargs. Passing both co-primary gates may be recorded only as a **measured rung clear** vs this pinned opponent.

**Experiment ID:** `M-962` (exact-ID search of the repo found no prior use).

## Question (frozen)

On the same host, lexicon, rules, and matched 2500 ms **per-decision wall ceilings**, is the **tracked Mitsake champion** at git `cf6cd80f7ba9545256b1a399a4bfde6c51121958` stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT`?

This measures the **HEAD implementation with champion settings**. It does **not** compare a changed candidate against a frozen control.

## Isolated Mitsake tree (mandatory)

Do **not** benchmark the dirty working tree. Before invocation, create a **clean isolated checkout/worktree** of tracked HEAD:

```text
git worktree add --detach C:\GitHub\scrabble-wt-m962-cf6cd80f cf6cd80f7ba9545256b1a399a4bfde6c51121958
```

All panel **source** (Python engine modules, native extension built in the worktree, lexicon path) must come from that worktree. Unrelated dirty files in `C:\GitHub\scrabble` stay untouched. The worktree at this HEAD has **no** ignored `.venv`; **do not** create or copy a venv into it. Use the existing main-checkout interpreter as an **external** build/runtime interpreter only:

- Python command and `PYO3_PYTHON` must be exactly `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`
- `PYTHONPATH` must start with the worktree `mitsake` directory so `scrabble_engine` and `scripts.ex043_macondo_panel` load from the clean tree (relative `--lexicon lexicons\nwl23.txt` is resolved after the wrapper `chdir`s to that directory)

Build the native extension **in the worktree** with that external interpreter, not with a worktree-local venv. Bare `maturin develop --release` from a clean worktree **fails** when `VIRTUAL_ENV` is unset. The frozen PowerShell procedure (cwd = worktree `mitsake/`) is exactly:

```powershell
$wtMitsake = "C:\GitHub\scrabble-wt-m962-cf6cd80f\mitsake"
$py = "C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe"
$env:VIRTUAL_ENV = "C:\GitHub\scrabble\mitsake\.venv"
$env:PYO3_PYTHON = $py
Set-Location $wtMitsake
& $py -m maturin develop --release
```

Do **not** invoke `maturin` without `VIRTUAL_ENV` set to that venv. Do **not** use worktree `.\.venv\Scripts\python.exe` (there is none). `python -m maturin develop` installs the `.pyd` into that interpreter’s site-packages; PYTHONPATH does **not** replace the native module.

Record the **actual loaded compiled** native `.pyd` SHA-256 (wrapper provenance `native_extension`) **before the first game**. Do **not** hash `scrabble_native\__init__.py`. `importlib.util.find_spec("scrabble_native")` origin on this host is that `__init__.py`; the compiled module is `scrabble_native.scrabble_native` → `site-packages\scrabble_native\scrabble_native.cp313-win_amd64.pyd` (name may include the ABI tag). The wrapper must resolve that `.pyd` from the **configured interpreter’s installed package**, fail closed if the extension is missing, ambiguous, a `.py` file, or from a different package, and hash the file that will be loaded. If worktree `HEAD` is not `cf6cd80f7ba9545256b1a399a4bfde6c51121958`, stop; do not invoke seeds.

Invoke the panel through the outcome-blind wrapper at `C:\GitHub\scrabble\mitsake\scripts\m962_outcome_blind_panel.py` (main checkout path; SHA-256 frozen in **Execution-preflight correction** below). That wrapper verifies worktree HEAD, sets/validates `PYTHONPATH` and `PYO3_PYTHON`, hashes the loaded `.pyd` before `panel.main`, imports `scripts.ex043_macondo_panel` from the worktree, and refuses `--turn-jsonl-out`.

## Champion package (exact; `AI_Vault/CHAMPION_REGISTRY.md`)

ID `champion-guarded-legacy-depth1`. No inference/config overrides beyond pinning this package and the matched 2500 ms decision ceiling.

| Knob | Frozen value |
| --- | --- |
| Backend | Rust (`SCRABBLE_ENGINE=rust`) |
| `rollout_depth` | 1 |
| `rollout_utility` | `legacy` |
| `reply_eval` | `max_score` |
| `reject_score_sacrifice_override` | `True` (harness default; do not pass `--no-search-reject-score-sacrifice-override`) |
| Candidates × trials | 6 × 4 |
| Exact endgame | on; tile threshold **6** (`--search-exact-endgame-tile-threshold 6`, harness default) |
| Workers | **1** (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`) |
| Candidate pool / allocator / rack model | champion defaults (`equity`, `uniform`, `uniform`) |
| Parallel rollouts / M752 16-worker / depth-2 packages | **off** |

`scripts/ex043_macondo_panel.py` already defaults depth 1, 6×4, `max_score`, `legacy`, exact threshold 6, and `search_rollout_depth_ms_cap=2500`. Pass the ceiling flag below explicitly. Do **not** pass `--search-parallel-rollouts`, `--search-trials`, `--search-candidates`, `--search-rollout-depth`, opponent-rack / posterior / PEG / Stop99 / BAI / bag-cycle / symmetric-root flags, or any other treatment.

## Opponent pin

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`elite_play` shell ≈ `SIMMING_BOT` BestPlay; equivalent SIMMING alias `macondo-simming` must **not** be mixed in this panel) |
| Helper BotCode | `SIMMING_BOT` |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` |
| Binary SHA-256 | `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` (verified locally 2026-12-11; length 81399353) |
| Helper | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` |
| Helper SHA-256 | `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` (computed 2026-12-11 from file hash/metadata only; length 28987904; LastWriteTimeUtc 2026-12-07T08:28:33.8419561Z; matches audit prefix `a71a1a83…267e7d`) |
| Go module | `github.com/domino14/macondo` **v0.13.9** commit `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| `--macondo-dir` | `.tools/macondo-v0.13.9-localdata` (install root containing `macondo.exe`) |
| `MACONDO_DIR` | same install root |
| `MACONDO_DATA_PATH` | `.tools/macondo-v0.13.9-localdata/data` (**not** equal to `MACONDO_DIR`) |
| `MACONDO_CGP_BOT_EXE` | full path to the context-bound helper above |
| NWL23.kwg | `.tools/macondo-v0.13.9-localdata/data/lexica/gaddag/NWL23.kwg` SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | `.tools/macondo-v0.13.9-localdata/data/lexica/gaddag/NWL23.klv2` SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| Asset origin | copied locally from the existing v0.13.8 tree; **no NWL23 cloud transfer**; no NASPA contact |
| Macondo SIM threads | **1** (`MACONDO_BOT_SIM_THREADS=1`, `GOMAXPROCS=1`) |
| Default lexicon env | `MACONDO_DEFAULT_LEXICON=NWL23` |

Re-hash the four files immediately before invocation. Any mismatch stops the panel without invoking seeds.

## Matching, ceilings, and time accounting

Same host/OS/hardware (this registration host: Windows 10.0.26200). NWL23. WESPA scoring and end conditions; double-challenge ruleset (both engines emit only legal moves; no challenge protocol is simulated). **One search worker each.**

**Matched per-decision wall ceiling (2500 ms)** — a **cap**, not the efficiency endpoint:

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5`
- Mitsake: `--search-total-decision-deadline-ms 2500` (harness default `--search-rollout-depth-ms-cap` is also 2500; do not raise or lower it)

**Helper watchdog ≠ thinking time.** Set `MACONDO_CGP_BOT_TIMEOUT_SIM=600` as the CGP-helper subprocess watchdog only. Do **not** treat 600 s, helper IPC, helper-trace `wall_seconds`, or watchdog kills as Macondo thinking time. Record helper end-to-end wall and watchdog separately as **secondary integrity/accounting** metrics. A helper `timed_out=true`, `cpu_limit_fired=true`, or watchdog kill is an **integrity failure**.

**Actual whole-game thinking time** is the sum of **engine decision walls** inside each completed game, not the 2500 ms ceiling, not panel elapsed, and not helper-process wall.

Required telemetry (missing or nonfinite field = integrity failure, not a pass). Totals are **per game**. Games and helper calls run serially; the wrapper snapshots the helper-trace **byte offset** before each game and parses only newly appended rows after.

| Stream | Source | Use |
| --- | --- | --- |
| Mitsake decision wall | per-game `full_decision_wall_ms_total` **derived by the wrapper** as the sum of positive finite top-level `full_decision_wall_ms_by_decision` from `search_agent_game_diagnostics` after `row.update(...)` (canonical **game-row** field; missing/empty/invalid lists fail closed; nested-only `search_diagnostics` is not a per-game source — report-level `report["search_diagnostics"]` is an EX-043 aggregate) | **co-primary** efficiency numerator |
| Macondo decision wall | `collect_macondo_bestplay_wall` → per-game `macondo_bestplay_wall_ms_total` from helper `METRICS_JSON` `bestplay_elapsed_ns` (existing callback) | **co-primary** efficiency denominator (**not** helper `wall_seconds`) |
| Mitsake process CPU | Python `time.process_time()` delta spanning that game’s `play_search_vs_macondo`; write `mitsake_process_cpu_seconds` per game | secondary CPU ratio only |
| Macondo process CPU | helper-trace Windows `GetProcessTimes` `user_cpu_seconds + kernel_cpu_seconds` summed over that game’s appended records | secondary CPU ratio only |
| Helper IPC wall | helper-trace `wall_seconds` summed per game (`macondo_helper_wall_seconds_total`) | secondary integrity/accounting **only**; **never** the co-primary denominator |
| Helper watchdog | helper-trace `timed_out`, `cpu_limit_fired`, `MACONDO_CGP_BOT_TIMEOUT_SIM` | integrity / accounting; **never** substitute for decision wall or CPU |
| BestPlay context | `macondo_bestplay_context_errors`; every entry must be `""` | integrity |
| Call-count match | appended helper-trace row count == `len(macondo_bestplay_wall_ms_by_decision)` | integrity |
| Panel clocks | monotonic `perf_counter` start/stop around the 200-game loop; record worker env and budgets in JSON | resource cap |

The wrapper enables `collect_decision_wall=True` and `collect_macondo_bestplay_wall=True` on `play_search_vs_macondo` only (no engine/search default changes). Fail closed on missing/nonfinite counters, nonempty `context_error`, helper timeout/CPU-limit, or call-count mismatch. Do **not** substitute wall for CPU. Do **not** use panel elapsed, helper watchdog, or helper IPC wall as Macondo decision wall. Do **not** emit or read per-game spread, scores, or timing while the panel is in progress. Do **not** pass `--turn-jsonl-out`. Progress stdout may show **game index and seed only**. Final summary JSON is allowed only after every game completes.

`--search-warmup-native` is required. Trie/KLV warmup wall is **startup**, excluded from thinking-time sums.

## Seeds

- **100** fresh clusters, **200** games.
- Block **20299175–20299274 inclusive** (100 IDs). Collision search of vault/docs/JSON (word-boundary integers) found **no prior reservation or invocation** of this range; mentions of `20299175` were only the historical “next unused” pointer. Adjacent M-959 `20299135–20299174` is `RETIRED_STOP` and is not overlapped.
- `--base-seed 20299175 --games 200 --seat-swap-pairs`
- Adjacent seat swap: games `2k` and `2k+1` share seed `20299175+k`; `game_index` 0/1 assigns Mitsake to opposite seats. Do **not** pass `--preserve-agent-racks` (not requested).
- No replacements, retries, or seed substitution.
- **No prefix stopping or interim outcome peeks.** Do not inspect spreads, W-D-L, or efficiency ratios until **all 100 pairs** have passed integrity.
- Registry: `docs/plan/benchmark-seeds.md` lifecycle row `RESERVED_NOT_INVOKED` **after** this file exists. **Keep reserved; do not invoke** in the registration session.
- Never reuse M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`, `20298311–20298314`, or any `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` block.

## Command and environment (cwd = isolated worktree `mitsake/`)

PowerShell. Do not run this command until a later authorized execution session. Wrapper lives in the **main** checkout; `ex043` and engine imports load only from the **clean worktree**.

Wrapper path: `C:\GitHub\scrabble\mitsake\scripts\m962_outcome_blind_panel.py`  
Wrapper SHA-256: `e062e404fe25d365a6fe7c97bb431d57a6c100ef4ed8dd955c104bcba96705ed`  
(frozen before invocation after the 2026-12-11 execution-preflight correction; re-hash immediately before the first game with `Get-FileHash -Algorithm SHA256` on that path and stop on mismatch)

```powershell
$repo = "C:\GitHub\scrabble-wt-m962-cf6cd80f"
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
$env:MACONDO_CGP_BOT_EXE = "$root\.tools\macondo-cgp-bot-v0.13.9-context-bound.exe"
$env:MITSAKE_NWL23_KLV2_PATH = "$root\.tools\macondo-v0.13.9-localdata\data\lexica\gaddag\NWL23.klv2"
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = "$root\ai-vault-scrabble\AI_Vault\experiments\M-962_helper_trace.jsonl"
$env:EX043_OPPONENT_VERSION = "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound+SIMMING_BOT"
$env:PYTHONPATH = "$repo\mitsake"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

& $py "$root\mitsake\scripts\m962_outcome_blind_panel.py" `
  --isolated-worktree $repo `
  --experiment-id M-962 `
  --base-seed 20299175 `
  --games 200 `
  --seat-swap-pairs `
  --macondo-opponent macondo-elite `
  --macondo-dir "$root\.tools\macondo-v0.13.9-localdata" `
  --lexicon lexicons\nwl23.txt `
  --search-total-decision-deadline-ms 2500 `
  --search-warmup-native `
  --json-out "$root\ai-vault-scrabble\AI_Vault\experiments\M-962_results.json"
```

Do **not** pass `--turn-jsonl-out` or rack-capture turn flags. Do **not** pass `--overwrite` on a first run. Do **not** use `benchmarks/benchmark.py`, `paired_engine_benchmark.py`, or `--validate-only` for this court. Do **not** invoke `.\.venv\Scripts\python.exe` inside the worktree.

## Integrity (complete gate; all required before any inferential analysis)

Stop immediately, retire **the whole** reserved block as `INVOKED_RETIRED` or `RETIRED_STOP` (never roll back to `RESERVED_NOT_INVOKED`), and **do not** analyze outcomes or replace seeds if any of:

1. Worktree `HEAD` / native `.pyd` / binary / helper / KWG / KLV2 hash mismatch.
2. Wrong opponent id, BotCode ≠ `SIMMING_BOT`, workers ≠ 1, SIM threads ≠ 1, lexicon ≠ NWL23, or extra search flags.
3. Fewer than 200 complete legal games or fewer than 100 adjacent seat-swap pairs; any `truncated`; illegal move; helper timeout/watchdog; missing panel JSON or helper-trace JSONL; seed ≠ `20299175 + game_index // 2`. Turn JSONL is **not** part of this experiment.
4. Missing or nonfinite decision-wall or CPU fields as specified above; nonempty Macondo `context_error`; helper-trace call count ≠ Macondo decision count; wrapper SHA-256 mismatch.
5. Panel monotonic elapsed > **57600** s. If trackable, either side’s **sum of actual engine decision walls** > **36000** s.
6. Any interim peek of spreads or ratios before the complete gate.
7. Any replacement game or extra seed.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Let game rows be ordered in pairs `(2k, 2k+1)` for seed `s_k = 20299175 + k`, `k = 0…99`. Spread is Mitsake minus Macondo (`spread_search`).

**Primary strength.** For each seed, pair mean `d_k = (spread_0 + spread_1) / 2`. Report:

- sample mean `d̄` of `{d_k}` (n=100)
- two-sided 95% Student-t CI, df=99
- one-sided 95% lower bound `d̄ - t_{0.95,99} SE(d)`

**Strength hurdle (both required):** `d̄ ≥ +8` points/game **and** one-sided 95% lower bound `> 0`.

Also report W-D-L, seat-stratified means, and the two-sided CI as descriptive. Do not substitute win rate for spread.

**Co-primary efficiency (wall).** For each game `g`, `T^M_g` = `full_decision_wall_ms_total / 1000` (seconds); `T^O_g` = `macondo_bestplay_wall_ms_total / 1000` (seconds; BestPlay elapsed, **not** helper-trace `wall_seconds`). Zero or non-positive totals fail integrity. Per-seed ratio:

`r_k = exp( 0.5 (log(T^M_{2k}/T^O_{2k}) + log(T^M_{2k+1}/T^O_{2k+1})) )`

Report geometric mean of `{r_k}` and one-sided 95% upper bound on the log-t scale (df=99).

**Efficiency hurdle:** one-sided 95% upper bound **< 1.00**.

**Secondary CPU.** Same per-seed geometric ratio using **per-game** process CPU totals (`mitsake_process_cpu_seconds` vs summed helper `user_cpu_seconds + kernel_cpu_seconds`). Report geometric mean and one-sided 95% upper bound. **Do not** substitute CPU for wall. CPU cannot pass the efficiency co-primary. Helper IPC `wall_seconds` remains a separate accounting stream and is **not** this ratio.

## Decision rule

| Result | Action |
| --- | --- |
| Both strength and wall-efficiency hurdles pass, integrity complete | Record as a **measured rung clear** vs this pinned SIMMING package. Update evidence. **Do not** change champion defaults. User requests commit only after a serious hurdle / paper-grade result; this prereg does not itself commit. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **INCONCLUSIVE** or **FAIL** as registered. **Do not** weaken gates. Keep the overall strength goal **ACTIVE**. Do not retune champion knobs on these seeds. |
| Integrity stop | Retire the block. No outcome inference. |

This is **not** `champion-promotion`. ENABLE ladder clears do not transfer (`D-NWL23-SUPERSEDE`).

## Artifacts (raw; write only after invocation)

| Path | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-962_macondo_simming_champion_baseline_preregistration.md` | this freeze |
| `mitsake/scripts/m962_outcome_blind_panel.py` | outcome-blind wrapper (main checkout; hash frozen below) |
| `…/M-962_results.json` | panel JSON (after complete panel only) |
| `…/M-962_helper_trace.jsonl` | helper IPC wall / GetProcessTimes CPU / watchdog (not BestPlay wall) |
| `…/M-962_analysis.md` / `.json` | one-shot analysis after complete gate |
| `docs/plan/benchmark-seeds.md` | reservation row (`RESERVED_NOT_INVOKED` until an authorized execution session) |

Do **not** write `M-962_turns.jsonl`.

Record provenance in results JSON: worktree HEAD, dirty-flag of the **main** tree (must not be the run tree), native SHA-256, opponent version string, hashes above, env, worker counts, start/stop monotonic ns, elapsed s, per-side decision-wall sums, helper watchdog events.

Do **not** update `RESEARCH_LOG.md` until data exist.

## Explicit non-claims

- Not a comparison of a new search candidate.
- Not a default-depth or worker-count promotion.
- Heuristic `score_rate` / `Moves/Sec` are not this court.
- Per-decision 2500 ms ceiling is not game-total thinking time.
- Helper watchdog is not Macondo thinking time.
- Helper-trace `wall_seconds` is not Macondo BestPlay thinking time.

## Historical amendment (2026-12-11; **before** any results or invocation)

This amendment was written with **no games, matches, helpers, benchmarks, or seed-lifecycle changes**. Block **20299175–20299274** remains `RESERVED_NOT_INVOKED`. Strength hurdles are unchanged. Measurement protocol only:

1. External main-checkout CPython `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe` as `PYO3_PYTHON` and the Python command; worktree has no `.venv`; do not copy one in.
2. Co-primary wall is Mitsake `full_decision_wall_ms_total` vs Macondo `macondo_bestplay_wall_ms_total` (`bestplay_elapsed_ns`). Helper IPC wall and watchdog are secondary accounting.
3. CPU is secondary; totals are per game; Macondo CPU from helper-trace `GetProcessTimes` on newly appended serial records; call count must match Macondo decisions; every `context_error` must be empty.
4. No `--turn-jsonl-out`. Live stdout may show game index and seed only until the panel finishes.
5. Wrapper hash in this amendment (`4a85f5b6b5e89b056ce96f6b5f87f78f1678386e27fe65181f3ab77c44be0f03`, which itself superseded `87e02ae30ba57647ba9c6b468d59c7e70ebc18fc940b68da584de5105b8958ca` and `52aaecdd2c38ceff24cd919ed7cae1d390207c5dc9fece121b2b0cdee69b1815`) is **superseded** by the 2026-12-11 pre-result field-location correction below. Do not use any of those hashes.
6. Per-game fields written by the wrapper: `mitsake_process_cpu_seconds` (`time.process_time` around `play_search_vs_macondo`); `macondo_process_cpu_seconds` (sum of helper-trace `user_cpu_seconds + kernel_cpu_seconds`); `macondo_helper_wall_seconds_total` (IPC wall, **not** co-primary); `full_decision_wall_ms_total` (sum of the per-game wall list; **this amendment mistakenly named nested `search_diagnostics.full_decision_wall_ms_by_decision`** — corrected below); `macondo_bestplay_wall_ms_total` (BestPlay `bestplay_elapsed_ns`). Helper watchdog (`timed_out`, `cpu_limit_fired`) stays integrity-only.

## Protocol correction (2026-12-11; **before** any results or invocation)

This note corrects a **factual mismatch** in the amendment above. It does **not** change metrics, hypothesis, gates, or seeds. No games, matches, helpers, benchmarks, or seed-lifecycle edits.

The prior amendment **mistakenly** described production EX-043 game rows as carrying nested `search_diagnostics.full_decision_wall_ms_by_decision`. Source of truth: `mitsake/scrabble_engine/macondo_match.py` does `row.update(search_agent_game_diagnostics(search))`. That function returns a dict with `full_decision_wall_ms_by_decision`, so the actual per-game row has this field **top-level**, not in `row["search_diagnostics"]`. `ex043_macondo_panel.py` later adds aggregate `report["search_diagnostics"]`; that is **report-level**, not game-row data.

Canonical wrapper source is therefore per-game top-level `full_decision_wall_ms_by_decision`. Missing, empty, or invalid lists fail closed. Nested-only rows fail closed.

Wrapper `mitsake/scripts/m962_outcome_blind_panel.py` SHA-256 `aab1eeacb36434884c2432258693f948ba4da9cb6a1e0649213145bd62e36ca9` was frozen here **after** this correction and **before** any invocation. It **supersedes** `4a85f5b6b5e89b056ce96f6b5f87f78f1678386e27fe65181f3ab77c44be0f03`, `87e02ae30ba57647ba9c6b468d59c7e70ebc18fc940b68da584de5105b8958ca`, and `52aaecdd2c38ceff24cd919ed7cae1d390207c5dc9fece121b2b0cdee69b1815`. That hash is **itself superseded** by the 2026-12-11 execution-preflight correction below.

## Execution-preflight correction (2026-12-11; **before** any results or invocation)

This note records **execution preflight** discoveries. It does **not** change metrics, hypothesis, gates, or seeds. **No games, matches, helpers, benchmarks, or seed-lifecycle edits.** Block **20299175–20299274** remains `RESERVED_NOT_INVOKED`.

1. **Worktree native build.** `maturin develop --release` from the clean worktree initially failed because `VIRTUAL_ENV` was unset. It succeeds with this exact PowerShell (cwd = worktree `mitsake/`):

```powershell
$wtMitsake = "C:\GitHub\scrabble-wt-m962-cf6cd80f\mitsake"
$py = "C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe"
$env:VIRTUAL_ENV = "C:\GitHub\scrabble\mitsake\.venv"
$env:PYO3_PYTHON = $py
Set-Location $wtMitsake
& $py -m maturin develop --release
```

2. **Native hash target.** `importlib.util.find_spec("scrabble_native")` origin is site-packages `scrabble_native\__init__.py`. Hashing that `.py` (or an arbitrary worktree/stale glob) violates the requirement to record the **loaded compiled `.pyd`** before the first game. The wrapper must resolve `scrabble_native.scrabble_native` origin / loaded module path, require an existing `.pyd` under the configured interpreter’s site-packages, fail closed on `__init__.py`, missing/ambiguous candidates, or a different package, hash that file **before** `panel.main`, keep path/hash for provenance, and re-check unchanged after the panel returns.

3. **Wrapper hash.** `mitsake/scripts/m962_outcome_blind_panel.py` SHA-256 `e062e404fe25d365a6fe7c97bb431d57a6c100ef4ed8dd955c104bcba96705ed` is frozen here **after** this preflight correction and **before** any invocation. It **supersedes all prior hashes**, including `aab1eeacb36434884c2432258693f948ba4da9cb6a1e0649213145bd62e36ca9`, `4a85f5b6b5e89b056ce96f6b5f87f78f1678386e27fe65181f3ab77c44be0f03`, `87e02ae30ba57647ba9c6b468d59c7e70ebc18fc940b68da584de5105b8958ca`, and `52aaecdd2c38ceff24cd919ed7cae1d390207c5dc9fece121b2b0cdee69b1815`. Re-hash with SHA-256 of that file before the first game; mismatch is an integrity stop.

## Execution stop (2026-12-11; pre-first-game; no outcomes)

This appendix records an **integrity / setup failure**. It does **not** change the frozen question, gates, analysis, or seed identities. Do **not** treat it as FAIL/INCONCLUSIVE on spread or wall. Do **not** infer strength or efficiency.

**What ran.** An authorized execution attempt used the registered wrapper command, including `--search-total-decision-deadline-ms 2500`, against champion package `champion-guarded-legacy-depth1` (`rollout_depth=1`; `AI_Vault/CHAMPION_REGISTRY.md`).

**Exact stop.** `SearchAgent.__init__` in `mitsake/scrabble_engine/agents.py` lines **538–541** raises:

`ValueError: total_decision_deadline_ms requires a positive deadline and rollout_depth=2`

when `total_decision_deadline_ms is not None` and (`total_decision_deadline_ms <= 0.0` **or** `rollout_depth != 2`). Champion depth 1 therefore cannot accept the registered 2500 ms full-decision flag.

**What was not produced.** No game started. No Macondo helper call. No `M-962_results.json`. No `M-962_helper_trace.jsonl`. No helper trace. No spread/W-D-L/wall ratio. Absence of those artifacts is **not** a pass.

**Seeds.** Block **20299175–20299274** stays **`INVOKED_RETIRED` permanently** (set before the first arm per root `AGENTS.md`; never roll back to `RESERVED_NOT_INVOKED`; never reuse). No replacement, retry, or prefix peek.

**Follow-on.** A fair 2500 ms-per-decision comparison to Macondo BestPlay 2.5 s requires a **new** opt-in capability: `total_decision_deadline_ms` on `rollout_depth=1`. That is registered separately as **M-963**. M-962 is closed as an integrity stop, not a strength court.
