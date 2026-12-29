# Mitsake Research Observatory

Localhost-only live observability dashboard for the 24/7 Mitsake development
thread, with a limited localhost control endpoint (`POST /api/control`:
`all_go`, `finish_current`, `stop_all`) above the Overview heading. Control
writes `USER_CONTROL.json` and, for stop/finish actions, uses local OpenCode
control endpoints to pause/interrupt/cancel. It needs **no inference calls**, no
dependency install, and no database. The main agent keeps producing its normal
research records; the dashboard consumes them.

**URL:** http://127.0.0.1:8787

## Architecture

- **Pure parsers (`observability/parsers.py`):** JSONL tolerating concatenated/
  malformed/partial records, Markdown preregistration/closeout parsing, outcome
  classification from recorded prose (original excerpt always shown), config
  compatibility signatures, outcome-preserving ETA math, encryption-free secret
  redaction, job command feature extraction, process attribution.
- **Deterministic collectors (`observability/collectors.py`):**
  - `RuntimeCollector` (4 s): OpenCode localhost read-only `/api/session*`,
    `/api/session/active`, inbox, session message recency, goal KV, job table.
  - `ContextCollector` (10 s): `/api/experimental/session/<id>/context/usage`.
  - `AllowanceCollector` (30 s): `/api/experimental/usage/limits`, optional
    bounded local projection samples in `runtime/allowance_history.jsonl`.
  - `ProcessCollector` (10 s): read-only Win32_Process CIM query for relevant
    process names; sampled CPU delta; no termination/pruning.
  - `ExperimentCollector` (3 s): OpenCode job rows (DB errors preserve the last
    snapshot instead of reporting a false idle state), direct multi-arm
    `run main <arm>`/foreach command parsing, incremental progress JSONL
    readers (byte offset, partial-line buffer, truncation/rotation and replaced-
    file identity detection), newest deterministic progress selection,
    preregistration/audit/exit/freeze artifacts with failure reasons,
    `EXPERIMENTS.jsonl`.
  - `SupervisorCollector` (3 s): authoritative
    `docs/research/persistence/EXECUTION_STATE.json` state machine and recovery
    history.
  - `HistoryCollector` (10 s): experiment register (including `experiment_id`
    alias records), latest closeout/prereg, compatible condition groups,
    baseline champion/backlog/negative excerpts.
  - `EfficiencyCollector` (12 s): main/harness/other session token/cache
    counters from `session_v2`.
  - `FoundationHealthCollector` (60 s): read-only foundation health, production
    identity/drift, restrictions/blockers, descriptive ROI and capability index
    presence via `docs/research/foundation/foundation_guard.compute_health`.
  - `GitSyncCollector` (30 s): read-only local state file from
    `docs/research/workflow/git_sync.py` at
    `%LOCALAPPDATA%\Mitsake\git_sync\state.json` (or
    `MITSAKE_GIT_SYNC_STATE_DIR`); reports branch role, protected integration
    branches (`main`), state head/ahead/halted/error/overdue plus live local
    branch/HEAD, `pending_next_sync` when local commits arrived after the
    last 30-minute sync, and `branch_changed_since_sync` when the checked-out
    branch differs, and raises git-sync alerts. Automatic sync never pushes
    `main`; allowlist is `develop`, `harness/*`, and explicitly designated
    `research/*`. No network calls from the dashboard.
- **Backend (`observability/server.py`):** stdlib `ThreadingHTTPServer` bound to
  `127.0.0.1`; precomputed snapshots served JSON; independent per-collector
  workers prevent a slow API/subprocess query from stalling local collectors;
  strict read-only (POST/PUT/DELETE/PATCH return 405); `/api/health`;
  HEAD/keep-alive-safe responses; CSP/security headers; artifact viewer
  restricted to `docs/research/` and `ai-vault-scrabble/AI_Vault/experiments/`
  with 64KB limit, secret redaction, and preserved line breaks.
- **Frontend (`observability/static/`):** vanilla HTML/CSS/JS, dark responsive
  layout, polls `/api/snapshot` every 3 s with in-flight guard, timeout and
  render-error rollback (incremental polling chosen over SSE to avoid
  persistent connections while localhost polling is ~57 ms snapshot avg and
  no LLM cost); refresh preserves active search focus/selection, expanded
  details, and window/experiment-tree pane scroll positions; all evidence
  links up to a bounded count; unavailable experiment
  telemetry is labeled distinctly from between-experiments state. Tabs:
  Overview (current experiment, latest completed, processes, agent state),
  Experiment history (search/filter, CI chart by compatible config group,
  outcomes, backlog/negative excerpts), Context & allowance, Foundation health
  (identity status/drift, verified/failed/unknown/stale/not_applicable counts
  with no composite score, blockers/restrictions, ROI, remediation items/
  subsystems), System & provenance. All dynamic text is inserted via DOM
  `textContent` nodes; no `innerHTML`, no external resources.

## Run / stop / health

```powershell
# Start (hidden background, idempotent, localhost only; no admin needed):
powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\GitHub\scrabble\observability\start_dashboard.ps1

# Stop (verifies process identity before stopping):
powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\GitHub\scrabble\observability\stop_dashboard.ps1

# Health check / snapshot:
Invoke-RestMethod http://127.0.0.1:8787/api/health
Invoke-RestMethod http://127.0.0.1:8787/api/snapshot

# Direct foreground run (debug):
C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe C:\GitHub\scrabble\observability\server.py --host 127.0.0.1 --port 8787
```

Runtime files: `observability/runtime/server.pid`, `server.log`,
`server.err.log`, `allowance_history.jsonl` (bounded local samples only).
Screenshot: `observability/screenshot.png`.

### Windows Task Scheduler (prepared, NOT registered by this task)

The existing supervisor task was not modified and no OS service was installed.
If automatic dashboard startup is desired, register a per-user interactive task
(explicit authorization required):

```powershell
$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' `
  -Argument '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File C:\GitHub\scrabble\observability\start_dashboard.ps1' `
  -WorkingDirectory 'C:\GitHub\scrabble'
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
Register-ScheduledTask -TaskName 'Mitsake-Research-Dashboard' -Action $action -Trigger $trigger -Description 'Mitsake local read-only dashboard' -Force
# Disable/remove: schtasks /Change /TN "Mitsake-Research-Dashboard" /DISABLE ; schtasks /Delete /TN "Mitsake-Research-Dashboard" /F
```

Dashboard failure/crash does not affect research; main agent/supervisor continue.
Do not add dashboard instructions to the main agent prompt.

## Data-source inventory & provenance

| Displayed data | Authoritative source | Update / derivation |
| --- | --- | --- |
| Main session/model/reasoning/activity | OpenCode `/api/session/<id>`, `session_v2`, `session_message` read-only SQLite | API every 4 s; title/model from live session; last assistant/user/synthetic message time |
| Operational state/goal/supervisor health/recovery | `docs/research/persistence/EXECUTION_STATE.json` (supervisor state machine) + OpenCode goal KV | shown verbatim; healthy = state file age ≤180 s; no competing state machine |
| Current experiment id/title/hypothesis/arms/acceptance/budget/links | OpenCode `job` table + vault `M####_*preregistration.md` / `EXPERIMENTS.jsonl` + job command features | deterministic parsers; titles/hypotheses are excerpts from actual prereg, never generated |
| Progress / total / per-arm status | Vault `M####_main_<arm>_progress.jsonl` incremental (`panel_start.games`, `game_complete`, `game_start`, errors) + job arms/games | byte-offset tailing; partial line buffered; malformed counted; rotation resets; counters never mutated |
| ETA | Completed game timestamps (`completed_unix_ns` intervals; fallback `row.wall_seconds`) | median interval × remaining units; p25/p75 range when ≥2 samples; confidence high (n≥8, CV≤0.25), moderate (n≥3, CV≤0.5), else low; pending/unmeasured arms force low confidence and label throughput extension; unknown totals ⇒ indeterminate; zero remaining ⇒ complete |
| Live processes / CPU / memory / attribution | Read-only `Win32_Process` CIM query (relevant names), sampled CPU from cumulative User+Kernel time delta; experiment IDs from active job commands; ancestry for child processes | PID+creation time is identity (protects PID reuse); direct experiment-id match, else inherited ancestry, else `uncertain`; harness/dashboard paths classified separately; disappeared processes listed with "exit code not observed" unless exit JSON exists |
| Latest completed experiment / outcome / metrics / conclusion/next | `docs/research/EXPERIMENTS.jsonl` + newest `ai-vault.../experiments/M*_closeout*.md`, linked prereg | latest by experiment number (closeout included if absent from register); outcome class derived from recorded outcome text rules, original text retained; missing metrics shown "not recorded"; no strength inference by dashboard |
| Experiment history / compatibility groups | Valid objects in `EXPERIMENTS.jsonl` (tolerates extra JSON objects/malformed line; preserved parse issues) + latest closeout | delta MP chart only records with numeric `delta_mp` + `mp_ci95`; config signature normalizes cluster/game counts only; different groups colored/legend-separated, never joined into one curve |
| Baseline champion / validated improvements | `SESSION_CHECKPOINT.md` baseline line, `CHAMPION_REGISTRY.md` excerpt, records with accepted/validated outcome | excerpts only; if none newly accepted, explicitly says so |
| Context/cache/compaction | `/api/experimental/session/<id>/context/usage` | measured/estimated/limit, weighted cache hit = cacheRead/(input+cacheRead+cacheWrite), compaction count |
| Subscription allowance | `/api/experimental/usage/limits` | meters percent/limited/resets; projection from local snapshot deltas only if ≥2 timed samples; list prices never used |
| Token consumption attribution | `session_v2` cumulative counters | main session id from supervisor state; harness id from launch env (`OPENCODE_SESSION_ID` → `OBSERVABILITY_HARNESS_SESSION_ID`); other sessions listed individually |
| Collector health/freshness | In-process collector metadata | last attempt/success/error/age/duration/interval; failed collectors retain last data and flag stale; `/api/health` returns degraded with unhealthy list |

Research prose (`README`, checkpoint, backlog, negative results, artifact
excerpts) is displayed as source excerpts, not interpreted into new conclusions.

## Known gaps / unavailable data (explicit in UI)

- GPU utilization/memory unavailable (no supported local telemetry configured).
- Full OpenCode compaction event timestamps aren't persisted locally; current
  compaction counter/state shown; supervisor/telemetry transition history shown.
- Exact exit codes for OS processes that disappear without a matching
  `M..._exit.json` artifact are marked "not observed".
- Allowance projection unavailable until ≥2 timed local samples exist.
- Some experiment metrics/sample sizes are absent from records; shown "not
  recorded" rather than inferred.
- Native 50-round/stall lifecycle history only as exposed by supervisor state.

## Verification

- 44 isolated unit/integration tests:
  `mitsake\.venv\Scripts\python.exe -m unittest discover -s observability\tests -p "test_*.py" -v`
  covering parsers, malformed/partial/rotated/replaced JSONL, outcomes,
  compatible config groups, ETA stable/variable/indeterminate/complete/paused,
  direct and foreach command parsing, concurrent experiments, latest
  completed/pending/missing records, process attribution/PID reuse/start/stop/
  CPU, stale/DB-error collector preservation, isolated collector workers,
  allowance projection with malformed history lines, foundation collector
  fixture/missing/unavailable wrapping, foundation snapshot alerts/tab/status
  labels, lowercase m-panel command extraction, git-sync pending/branch-change/
  blocked/error/stale alerts and UI tokens, progress parse/integrity failure
  alerts, runtime DB error alerts, HTTP health/security/read-only/HEAD
  keep-alive/artifact line-preservation, frontend robustness/syntax, and no
  hard-coded live research values.
- Live verification evidence and measured resource overhead:
  `observability/LIVE_VERIFICATION.md`.
