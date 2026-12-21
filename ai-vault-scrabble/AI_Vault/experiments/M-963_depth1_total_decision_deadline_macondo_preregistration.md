# M-963 — opt-in depth-1 full-decision deadline vs Macondo v0.13.9 SIMMING

**Status:** preregistered 2026-12-11. **Implementation freeze recorded 2026-12-11.** Freeze-path re-hash passed. Seeds **20299275–20299374** are `INVOKED_RETIRED` permanently. Targeted tests passed (146). Authorized panel ran once and **stopped on wrapper integrity** (`M962IntegrityError: Macondo context_error is not empty at decision 0`). `M-963_results.json` absent. Helper trace present (bytes only; not opened). **No strength or efficiency verdict.** Never roll this block back. See appendix **Execution stop**.

**Class:** external strength **and** efficiency comparison of an **opt-in candidate**, not of champion defaults. Champion registry and SearchAgent defaults stay unchanged. This prereg does **not** authorize pre-result commits or champion promotion / default changes. If both registered hurdles pass with complete integrity and route-required correctness, make the explicit scoped milestone commit of cycle-owned source and evidence per root `AGENTS.md` and the owner instruction. If gates fail or are inconclusive, make **no** milestone commit. Champion promotion remains separately governed by adoption criteria.

**Experiment ID:** `M-963` (exact-ID search of the repo found no prior use).

## Why this candidate (source facts)

M-962 tried a matched 2500 ms per-decision ceiling on **champion** `rollout_depth=1` by passing `--search-total-decision-deadline-ms 2500`. That panel **stopped before game 1**. Constructor `mitsake/scrabble_engine/agents.py` **538–541** raises `ValueError: total_decision_deadline_ms requires a positive deadline and rollout_depth=2`. No game, helper, or result JSON. Block **20299175–20299274** remains `INVOKED_RETIRED`. That is an integrity stop, not a strength verdict.

Existing depth-1 `rollout_depth_ms_cap` (harness default 2500 in `ex043_macondo_panel.py` 447–448) is **not** a full-decision deadline:

| Path | Finding |
| --- | --- |
| Constructor | `total_decision_deadline_ms` allowed only when `rollout_depth == 2` (`agents.py` 538–541). Regression `mitsake/tests/test_depth2_rollout.py` `test_total_decision_deadline_budget_accounting` currently **requires** `ValueError` at `rollout_depth=1`. |
| Native depth 1 | `native_bridge.native_search_choose` (`native_bridge.py` 882–906) calls `scrabble_native.search_choose` with **no** `cap_ms` / deadline argument. `lib.rs` `search_choose` (3567–3620) and `search.rs` `search_choose_legacy` (1412–1461) run the full candidate×trial loop with **no** `cap_reached`. |
| Native depth 2 | `native_search_choose_depth2` **does** pass remaining budget via `_remaining_decision_budget_ms` (`native_bridge.py` 1028–1036) into `search_choose_depth2(..., cap_ms, ...)`. |
| Python depth 1 | `_choose_impl` `elif rollout_depth == 1` (`agents.py` 2402–2458) evaluates all ranked roots and all trials; **no** `_cap_reached`. |
| Dispatch | Remaining-budget shrink before native search runs only when `self.rollout_depth == 2 or self.adaptive_late_game_depth` (`agents.py` 2230–2250). Champion depth 1 takes `native_search_choose` instead. |
| Exact endgame | Bounded exact (`native_solve_exact_bounded`) is used only if `total_decision_deadline_ms is not None` (`agents.py` 2044–2076). Champion depth 1 with default `None` uses unbounded `native_solve_exact`. |
| Defaults | `total_decision_deadline_ms: float \| None = None` (`agents.py` 438). Champion ID `champion-guarded-legacy-depth1` (`CHAMPION_REGISTRY.md`): depth 1, 6×4, `legacy`, `max_score`, exact on, threshold 6. EX-043 default depth is 1 (`ex043_macondo_panel.py` 446). |

Do **not** treat stored `rollout_depth_ms_cap=2500` as an enforced depth-1 wall. A fair comparison to Macondo BestPlay context `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` needs an **opt-in** cooperative deadline across the **full** SearchAgent decision (root generation, search, exact endgame) that still returns a **legal** move if the deadline is reached. Overrun is telemetry/integrity, not a hidden substitute for wall.

## Question (frozen)

On the same host, lexicon, rules, one worker, and matched 2500 ms **per-decision wall ceilings**, is the **opt-in candidate**

`champion-guarded-legacy-depth1` **plus** `total_decision_deadline_ms=2500`

stronger **and** cheaper in **actual whole-game engine decision wall** than pinned Macondo v0.13.9 `SIMMING_BOT`?

This measures the **capped candidate**, not un-capped champion defaults. Champion defaults remain `total_decision_deadline_ms=None`.

## Implementation prerequisite (this live route; before any match)

Implement **only** opt-in depth-1 support for `total_decision_deadline_ms` in a **clean candidate worktree** (do not use the dirty main tree as the match tree). Champion defaults must stay `None` / depth 1 unchanged unless the flag is passed.

Required behavior when the flag is set to a positive budget and `rollout_depth=1`:

1. Constructor accepts a positive `total_decision_deadline_ms` at depth 1 (update the existing depth-1 `ValueError` test; keep rejecting non-positive deadlines).
2. Cooperative remaining budget covers **root generation, search, and exact endgame** on the champion Rust depth-1 path (not search-only; not depth-2-only).
3. If the deadline is reached, return a **legal** move (existing fallback / incumbent / equity-top is acceptable if legal). Do not hang, panic, or emit an illegal play.
4. Record `decision_deadline_overrun_ms` (and existing overrun counters). Overrun is **not** clipped out of `full_decision_wall_ms`; actual wall is the efficiency numerator.
5. Default `SearchAgent()` / champion kwargs without the flag remain unchanged.

**Targeted correctness (must pass before `--search-total-decision-deadline-ms` is passed to a panel):** constructor depth-1 accept/reject; remaining-budget accounting; depth-1 native/Python path honors the budget (cap-hit or early stop observable); exact-endgame path uses remaining budget when the flag is set; legal move on an expired budget; champion default still rejects nothing new and still has `total_decision_deadline_ms is None`.

**Do not** pass the EX-043 API flag on a match until that implementation is **frozen** (worktree HEAD + native `.pyd` hash recorded) and those targeted tests pass. Route-required retain checks in `CONSTRAINTS.md` apply before keep/retain of the candidate sources. This prereg does **not** authorize pre-result commits or champion promotion / default changes. A scoped milestone commit is allowed **only after** both registered hurdles pass with complete integrity and route-required correctness (root `AGENTS.md`). Fail / inconclusive → **no** milestone commit. Champion promotion remains separately governed by adoption criteria.

## Candidate package (match arm; after freeze)

Same knobs as `champion-guarded-legacy-depth1`, **plus** the opt-in deadline:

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

Do **not** pass `--search-rollout-depth`, parallel/BAI/PEG/Stop99/bag-cycle flags, or raise/lower the 2500 ms budget. Harness `search_rollout_depth_ms_cap` may remain 2500 as today; it is **not** a substitute for the full-decision flag.

## Opponent pin

Same pins as M-962 (re-hash immediately before any future invocation; mismatch stops without invoking seeds):

| Item | Pin |
| --- | --- |
| Opponent id | `macondo-elite` (`SIMMING_BOT`) |
| Macondo binary | `.tools/macondo-v0.13.9-localdata/macondo.exe` SHA-256 `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070` |
| Helper | `.tools/macondo-cgp-bot-v0.13.9-context-bound.exe` SHA-256 `a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d` |
| Go module | `github.com/domino14/macondo` v0.13.9 `8a2a24b89445e52162b37ff850e2c1f944fca797` |
| `MACONDO_DIR` / `MACONDO_DATA_PATH` | install root / `data` child (not equal) |
| NWL23.kwg | SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba` |
| NWL23.klv2 | SHA-256 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa` |
| SIM threads | **1** (`MACONDO_BOT_SIM_THREADS=1`, `GOMAXPROCS=1`) |
| BestPlay context | `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` |
| Helper watchdog | `MACONDO_CGP_BOT_TIMEOUT_SIM=600` (integrity only; **not** thinking time) |

No NWL23 cloud transfer. No NASPA contact.

## Matching, ceilings, and time accounting

Same host (Windows 10.0.26200). NWL23. WESPA / double-challenge (legal moves only). **One search worker each.**

**Matched per-decision wall ceiling (2500 ms)** — a **cap**, not the efficiency endpoint:

- Macondo: `MACONDO_BOT_DECISION_TIMEOUT_SEC=2.5` (BestPlay context)
- Mitsake candidate: `--search-total-decision-deadline-ms 2500` **after** depth-1 support is frozen

**Actual whole-game thinking time** is the sum of **engine decision walls** inside each completed game (`full_decision_wall_ms_total` vs `macondo_bestplay_wall_ms_total` from `bestplay_elapsed_ns`). Not the 2500 ms ceiling, not panel elapsed, not helper IPC `wall_seconds`, not watchdog.

Required per-game telemetry (missing/nonfinite = integrity failure). Same streams as M-962: Mitsake `full_decision_wall_ms_by_decision` **top-level** after `row.update(search_agent_game_diagnostics)`; Macondo BestPlay wall; process CPU secondary; helper IPC/watchdog integrity-only. Also record deadline overrun counts/ms; **do not** hide, clip, or substitute overrun.

`--search-warmup-native` required. Trie/KLV warmup is startup, excluded from thinking-time sums. No `--turn-jsonl-out`. No prefix peeking. Progress may show game index and seed only.

## Seeds

- **100** fresh clusters, **200** adjacent seat-swap games.
- Block **20299275–20299374 inclusive**.
- `--base-seed 20299275 --games 200 --seat-swap-pairs` (do not pass `--preserve-agent-racks`).
- Games `2k` and `2k+1` share seed `20299275+k`; `game_index` 0/1 assigns seats.
- No replacements, retries, prefix stop, or seed substitution.
- **Collision scan (2026-12-11, docs only; no `--validate-only`):** word-boundary search of lifecycle rows and experiment artifacts for `20299275`–`20299374`. **No prior reservation or invocation.** The only `20299275` hits were historical next-unused pointers in `TASK.md` / `AGENT_CURRENT.md` (not registrations; ignored). Adjacent M-962 `20299175–20299274` is `INVOKED_RETIRED` and is not overlapped. False-positive floats/hashes containing those digits were ignored.
- Registry row `INVOKED_RETIRED` immediately before the first arm (was `RESERVED_NOT_INVOKED` until freeze-path re-hash). Never roll back.
- Never reuse M-962 `20299175–20299274`, M-958 `20299095–20299134`, M-959 `20299135–20299174`, `20298935–20298974`, or any `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` block.

## Integrity (complete gate; all required before inferential analysis)

Stop immediately, retire **the whole** reserved block as `INVOKED_RETIRED` or `RETIRED_STOP` (never roll back), and **do not** analyze outcomes if any of:

1. Candidate worktree / native `.pyd` / binary / helper / KWG / KLV2 hash mismatch vs freeze; or flag passed on an unfrozen tree.
2. Wrong opponent, BotCode ≠ `SIMMING_BOT`, workers ≠ 1, lexicon ≠ NWL23, extra search flags, or **missing** `--search-total-decision-deadline-ms 2500`.
3. Constructor/runtime `ValueError` on the deadline flag (M-962 class of setup failure).
4. Fewer than 200 complete legal games or 100 seat-swap pairs; truncated; illegal move; helper timeout/watchdog; missing panel JSON or helper-trace JSONL; seed ≠ `20299275 + game_index // 2`.
5. Missing/nonfinite wall or CPU fields; nonempty Macondo `context_error`; helper-trace count ≠ Macondo decision count.
6. Panel monotonic elapsed > **57600** s. If trackable, either side’s **sum of actual engine decision walls** > **36000** s.
7. Any interim peek of spreads or ratios; any replacement game.

Deadline overrun, if present, is **reported**. It does not by itself pass or fail the efficiency co-primary; missing overrun telemetry when the flag is set is an integrity failure.

## Analysis freeze (one-shot; after 100/100 integrity-passed pairs only)

Pairs `(2k, 2k+1)` for seed `s_k = 20299275 + k`, `k = 0…99`. Spread is Mitsake minus Macondo (`spread_search`).

**Primary strength.** Pair mean `d_k = (spread_0 + spread_1) / 2`. Report sample mean `d̄` (n=100), two-sided 95% Student-t CI (df=99), and one-sided 95% lower bound `d̄ - t_{0.95,99} SE(d)`.

**Strength hurdle (both required):** `d̄ ≥ +8` points/game **and** one-sided 95% lower bound `> 0`.

**Co-primary efficiency (wall).** Per game `T^M_g` = `full_decision_wall_ms_total / 1000`; `T^O_g` = `macondo_bestplay_wall_ms_total / 1000` (BestPlay, **not** helper `wall_seconds`). Zero/non-positive totals fail integrity.

`r_k = exp( 0.5 (log(T^M_{2k}/T^O_{2k}) + log(T^M_{2k+1}/T^O_{2k+1})) )`

Geometric mean of `{r_k}` and one-sided 95% upper bound on the log-t scale (df=99).

**Efficiency hurdle:** one-sided 95% upper bound **< 1.00**.

**Secondary CPU:** same geometric ratio on per-game process CPU. Cannot pass the efficiency co-primary.

## Decision rule

| Result | Action |
| --- | --- |
| Both hurdles pass, integrity complete | Record as a **measured rung clear of this opt-in capped candidate** vs this pinned SIMMING package. **Do not** change champion defaults. After complete integrity and route-required correctness, make the explicit scoped milestone commit of cycle-owned source and evidence per root `AGENTS.md` and the owner instruction. Champion promotion remains separately governed by adoption criteria. |
| Either hurdle fails, CI includes the hurdle, or incomplete | **INCONCLUSIVE** or **FAIL** as registered. **Do not** weaken gates. Keep LOOP **ACTIVE**. Do not retune on these seeds. **No** milestone commit. |
| Integrity stop | Retire the block. No outcome inference. |

Not `champion-promotion`. ENABLE ladder clears do not transfer.

## Artifacts

| Path | Role |
| --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/M-963_depth1_total_decision_deadline_macondo_preregistration.md` | this freeze |
| `ai-vault-scrabble/AI_Vault/experiments/M-963_candidate_freeze_manifest.json` | pre-invocation source / `.pyd` / wrapper freeze |
| `docs/plan/benchmark-seeds.md` | **20299275–20299374** `INVOKED_RETIRED` (set before first arm) |
| `…/M-963_results.json` | panel JSON **after** a complete authorized panel only |
| `…/M-963_helper_trace.jsonl` | helper IPC / CPU / watchdog (not BestPlay wall) |
| `…/M-963_analysis.md` / `.json` | one-shot analysis after complete gate |

Do **not** write turn JSONL. Implementation freeze, wrapper/command, and native `.pyd` hashes are recorded in **Pre-result implementation freeze (2026-12-11)** below.

## Pre-result implementation freeze (2026-12-11; **before** any results or invocation)

This section records a **pre-invocation freeze**. It does **not** change hypotheses, gates, seeds, champion defaults, or add any outcome. No match, helper, benchmark, or seed-lifecycle transition ran in this freeze session. Tests were **not** rerun here.

**Worktree.** `C:\GitHub\scrabble-wt-m963-depth1-deadline`, branch `codex/m963-depth1-deadline`, baseline / `HEAD` `cf6cd80f7ba9545256b1a399a4bfde6c51121958`. Candidate sources are dirty (uncommitted) on that HEAD. Interpreter: main checkout `C:\GitHub\scrabble\mitsake\.venv`.

**Manifest.** `ai-vault-scrabble/AI_Vault/experiments/M-963_candidate_freeze_manifest.json` SHA-256 `f900d206763a3075f7edbf5b25818bd6f557ffbb1b3e35b82ac848653f8bba4d` (4565 bytes; live file hash at freeze write). Re-hash that file immediately before the first arm; mismatch is an integrity stop.

**Candidate source hashes (live worktree bytes):**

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

**Compiled interpreter `.pyd`.** `C:\GitHub\scrabble\mitsake\.venv\Lib\site-packages\scrabble_native\scrabble_native.cp313-win_amd64.pyd` SHA-256 `5473525b98f735aa2597beca9eb54197ab1876cbe3b40d13b3e9df27227e18e7` (2979328 bytes). Re-hash immediately before the first arm.

**Outcome-blind wrapper.** `C:\GitHub\scrabble\mitsake\scripts\m962_outcome_blind_panel.py` SHA-256 `e062e404fe25d365a6fe7c97bb431d57a6c100ef4ed8dd955c104bcba96705ed` (23347 bytes). Re-hash immediately before the first arm.

**Targeted tests (independently verified; not rerun in this freeze session).** Cwd worktree `mitsake/`; interpreter main `.venv`. Command:

`python -m pytest tests\test_m963_depth1_total_decision_deadline.py tests\test_depth2_rollout.py tests\test_moves.py tests\test_agents.py --override-ini addopts= -q --tb=line`

Result **146 passed in 10.15s**, exit 0 (2026-12-11T21:58:38Z). Targeted files: those four pytest paths.

**Prereg-relevant implementation limit (truthful).** The M-963 match backend is **Rust**. Python depth-1 root generation and search deadline support is **tested**. Python exact endgame **explicitly fails closed** because its solver (`solve_exact`) is **unbounded**. Rust exact uses the **remaining** full-decision budget.

**Invocation (do not run until re-hash + seed `INVOKED_RETIRED`).** PowerShell. Candidate worktree + main `.venv`. `--search-total-decision-deadline-ms 2500`. No `--turn-jsonl-out`. 200 games, base seed **20299275**. Output names **M-963**.

```powershell
$repo = "C:\GitHub\scrabble-wt-m963-depth1-deadline"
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
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = "$root\ai-vault-scrabble\AI_Vault\experiments\M-963_helper_trace.jsonl"
$env:EX043_OPPONENT_VERSION = "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound+SIMMING_BOT"
$env:PYTHONPATH = "$repo\mitsake"
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

& $py "$root\mitsake\scripts\m962_outcome_blind_panel.py" `
  --isolated-worktree $repo `
  --experiment-id M-963 `
  --base-seed 20299275 `
  --games 200 `
  --seat-swap-pairs `
  --macondo-opponent macondo-elite `
  --macondo-dir "$root\.tools\macondo-v0.13.9-localdata" `
  --lexicon lexicons\nwl23.txt `
  --search-total-decision-deadline-ms 2500 `
  --search-warmup-native `
  --json-out "$root\ai-vault-scrabble\AI_Vault\experiments\M-963_results.json"
```

Seeds **20299275–20299374** are `INVOKED_RETIRED` as of the authorized execution session (re-hash then transition **before** the first arm). Never roll back.

## Explicit non-claims

- Not a measurement of un-capped champion defaults.
- Not a default-depth, default-deadline, or worker-count promotion.
- Depth-1 `rollout_depth_ms_cap` is not this court.
- M-962 produced **no** strength or efficiency evidence.
- Heuristic `score_rate` / `Moves/Sec` are not this court.
- Per-decision 2500 ms is not game-total thinking time.
- Helper watchdog / IPC wall is not Macondo BestPlay thinking time.
- Pre-result commits and champion-registry / default edits are out of scope. A post-result scoped milestone commit is required only if both registered hurdles pass with complete integrity and route-required correctness; fail / inconclusive → no milestone commit. Champion promotion remains separately governed by adoption criteria.

## Appendix: Execution stop (2026-12-11)

This appendix records an **integrity stop**. It does **not** change the frozen question, gates, analysis, or seed identities. Do **not** treat it as FAIL/INCONCLUSIVE on spread or wall. Do **not** infer strength or efficiency. Do **not** open `M-963_results.json` (absent) or `M-963_helper_trace.jsonl` for outcome fields.

**Preflight.** Immediate re-hash of freeze paths, worktree HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958` on `codex/m963-depth1-deadline`, compiled `.pyd`, wrapper, Macondo binary/helper, NWL23 KWG/KLV2, and output absence all matched the freeze. **Preflight hash table: all matched.** Seed row was then set to `INVOKED_RETIRED` before the frozen PowerShell command.

**Command.** One invocation of the frozen PowerShell block in this preregistration. Exit **1**. Elapsed **36617** ms. Wrapper raised `M962IntegrityError: Macondo context_error is not empty at decision 0` (`m962_outcome_blind_panel.py` `attach_and_validate_game_telemetry`).

**Artifacts after stop.** `M-963_results.json` **absent**. `M-963_helper_trace.jsonl` **present**, **8491** bytes. **Retain that trace unopened** (do not read, hash, or analyze contents). Seeds **20299275–20299374** remain `INVOKED_RETIRED` **permanently**. Never roll this block back. **No retry** of this invocation or this seed block. No commit.

**No inference.** There is **no valid game-level result**. This is **not** FAIL/INCONCLUSIVE on spread or wall. Do **not** infer strength or efficiency. This stop does **not** demonstrate a cause beyond the wrapper integrity exception named above.

**Next (not a match).** Source-based diagnosis of why the pinned Macondo helper returned `context_error` at decision 0, **before any new match**. Do not open the helper trace or result files for that diagnosis. Any later match requires a **new** preregistration and a **fresh** unused seed block **after** that diagnosis. Keep **M-962** a separate integrity stop.
