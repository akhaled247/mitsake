# Live verification evidence (2026-12-26)

Dashboard running locally read-only at **http://127.0.0.1:8787** (pid from
`observability/runtime/server.pid`; launched hidden via
`observability/start_dashboard.ps1`; server health `ok`).

## Automated tests

Command:
`mitsake\.venv\Scripts\python.exe -m unittest discover -s observability\tests -p "test_*.py" -v`

Result: **23 tests passed**, 0 failures (0.8 s). Covered parsers/redaction,
malformed/concatenated/partial JSONL, outcomes (accepted/rejected/inconclusive/
failed/aborted/pending validation), compatible vs incompatible config groups,
ETA stable/variable/indeterminate/complete/paused, job command features,
incremental progress + partial line + rotation + malformed lines, multiple
concurrent active experiments, latest completed/pending/missing/malformed
records, process attribution/ancestry/uncertain/harness/opencode + CPU sampling
+ PID reuse + process disappearance, stale collector preservation on failure,
missing supervisor state, allowance projection, HTTP health/read-only method
rejection/CSP/artifact root restriction, frontend JS syntax, and production
source scan containing no hard-coded live research values/session IDs.

## Live values compared with authoritative sources (at ~14:14 local)

| Dashboard value | Observed live | Authoritative comparison | Result |
| --- | --- | --- | --- |
| Main session/title/model/state | `ses_d4ffcf811ffexxDHtXQbn6hjwu`, "24/7 Mitsake Development", `opencode-go/deepseek-v4.1-flash#high`, `WAITING_FOR_COMPUTATION` | OpenCode `/api/session`, supervisor `EXECUTION_STATE.json` | match |
| Supervisor state/reason | `WAITING_FOR_COMPUTATION` / `running_local_jobs_1` | `EXECUTION_STATE.json` state/reason | exact match (`True/True`) |
| Current experiment | `M1468: independent confirmation of common-rack paired trial sampling (retry after infrastructure stop...)` | vault `M1468_common_rack_pairing_confirmation_preregistration.md` + OpenCode job command | match |
| Hypothesis / acceptance present | `True` / `True` | prereg sections | match |
| Progress | control `97/120`, candidate pending `0/120`, total `97/240` (40.4%) | `M1468_main_control_progress.jsonl` `game_complete` count = **97** at same check | exact match |
| ETA | ~2803.5 s remaining (range/interval median 20.3s, CV 0.13, confidence low because candidate arm pending; method labeled) | derived from `completed_unix_ns` intervals | deterministic |
| Latest completed | `M1467`, class `Failed`, source `M1467_closeout.md`, hypothesis present `True` | closeout + `M1467_common_rack_pairing_confirmation_preregistration.md` | match |
| Main research processes | 4 attributed: python 32556 benchmark_runner (338 MB, CPU 13%), macondo-zig 32000 opponent_engine (191 MB), powershell 30160 shell_launcher, python 29324 benchmark_runner | read-only Win32_Process snapshot; task ids/commands match active job | match |
| Process groups | main_research 4, harness 1, opencode_service 3, uncertain 0, other 3, GPU unavailable | attribution rules; harness/opencode separated | verified |
| Context | 288,901 measured / 291,593 estimated / 1,000,000 (29.16%), weighted session cache hit 98.5437% | OpenCode `/context/usage` | match |
| Allowance | rolling 1% / weekly 6% / monthly 3%, none limited | `/api/experimental/usage/limits` | present; labels provider meters |
| History | 12 valid records, 1 parse issue preserved; 11 condition groups; latest closeout included as history row | `EXPERIMENTS.jsonl` tolerant parser (one concatenated/malformed line recovered) | verified |
| Secrets | service password not present in snapshot JSON; artifact viewer restricted; `POST/PUT/DELETE/PATCH` -> 405 | live API checks | verified |
| Rendered frontend | headless Chrome DOM 26,025 chars: contains CURRENT EXPERIMENT, M1468, LATEST COMPLETED EXPERIMENT, M1467, Live background processes, Agent operational status; no API connection error | actual rendered DOM | verified |

## Rendered screenshot

`observability/screenshot.png` — actual headless Chrome capture of
`http://127.0.0.1:8787/` (1600×1500 viewport, 241,520 bytes, 2026-12-26
14:15:24 local). Live values only; no static mock data.

## Measured resource overhead (25 s steady-state window, live session)

- Dashboard process (`python.exe`, pid 36096): **3.18% of one CPU core**
  (0.80 CPU-seconds over 25 s).
- Working set: **40.0 MB**; private memory: **26.1 MB**; 9 threads.
- API latency: `/api/snapshot` avg **30.9 ms** (10 requests, ~95 KB payload);
  `/api/health` avg **1.4 ms** (20 requests).
- Background refresh cadences: runtime 4 s, context 10 s, allowance 30 s,
  processes 10 s, experiments 3 s (incremental byte-offset progress),
  supervisor 3 s, history 10 s, efficiency 12 s, experiment directory listing
  cached 15 s; frontend polls snapshot 3 s.
- No inference/model endpoints are called; only localhost OpenCode status
  endpoints, local read-only SQLite, local files, and read-only process query.
- `server.err.log` empty after suppressing expected client connection resets.

## Remaining gaps / unverified

- GPU telemetry unavailable (displayed explicitly).
- Compaction event timestamps not exposed by local OpenCode API (counter/state
  only).
- Exact exit code for disappeared process without `M..._exit.json` unknown
  (labeled).
- Allowance projection needs ≥2 timed samples; currently shows unavailable/limited
  history as appropriate.
- Dashboard was launched manually in background; Windows Task Scheduler
  integration is documented but **not registered/activated** in this task.
- Live verification is a snapshot at the times shown; progress advances during
  experiment execution.


## Addendum: foundation health tab (2026-12-26, later verification)

- Re-ran `mitsake\.venv\Scripts\python.exe -m unittest discover -s observability\tests -p "test_*.py" -v`:
  **26 tests passed** (added fixture/unavailable foundation collector, snapshot
  foundation alerts, Foundation tab/status-label checks).
- Stopped old pid 36096 and restarted via `stop_dashboard.ps1` /
  `start_dashboard.ps1`; new pid **12984** on `http://127.0.0.1:8787`.
- `/api/health`: status `ok`, all 9 collectors including `foundation` healthy.
  First foundation collector run took ~1494 ms (cold caches), 60 s interval.
- `/api/snapshot` (~104 KB): `foundation.available=true`, counts
  `{verified:0, failed:0, unknown:11, stale:0, not_applicable:0}`, identity
  drift `verified_match_native_binary_stale`, alert `foundation_blockers`.
- Served `/app.js` contains `renderFoundation`; `/` contains
  `data-tab="foundation"`. No static live values added to production code.


## Addendum: guarded Git-sync status (2026-12-26)

- `GitSyncCollector` reads the out-of-repo daily-driver state
  `%LOCALAPPDATA%\Mitsake\git_sync\state.json` (no network from dashboard).
- After implementing `docs/research/workflow/git_sync.py`, running
  `--action sync --force` verified live remote head matched local head
  (`up_to_date`, `ahead_count=0`) and wrote state; dashboard restarted on pid
  **25580**.
- Live `/api/snapshot` (~104 KB): `git_sync.available=true`,
  `status=up_to_date`, `branch=main`, `ahead=0`, `overdue=false`, collector
  healthy; no git-sync alert generated. Served `/app.js` contains
  `renderGitSync`; System tab renders Git synchronization card.
- Tests: 29 observability tests pass (3 git-sync collector/alert/UI tests).


## Addendum: protected-main correction (2026-12-26)

- Corrected sync policy (v2) protects `main`, allows `develop`, `harness/*`, and
  explicitly listed `research/*` only; migrated shared checkout `main` ?
  `develop` at `30732d74` preserving all dirty work; `origin/main` unchanged at
  `30732d74`.
- Dashboard restarted (pid **39672**). Live `/api/snapshot`: branch `develop`,
  branch_role `development`, protected_branches `[main]`, status `pushed`,
  local/remote `b9312d89`, ahead 0, collector healthy, zero git-sync alerts;
  System tab shows branch role/protected integration/auto-push policy labels.
