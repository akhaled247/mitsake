# Operating-system persistence plan (Windows 11 Pro)

Inspection 2026-12-26: OS Windows 11 Pro (10.0.26200). OpenCode v2.6.7 background
service runs at `http://127.0.0.1:28895` (localhost only; do not expose publicly).
No scheduled task matches `*opencode*`; OpenCode service did not auto-start after
machine restart in current setup. Sleep/power settings were not inspected/modified;
do not change them without user authorization.

## Verified pieces

- `opencode service status|start|restart|stop|get|set` manages the background
  server separately from terminal UI. A server restart caused native goal pause
  (`The server restarted while the goal was active`), so persistence needs both
  service availability and goal resume.
- Native automations are stored in SQLite and run in every OpenCode server; they
  can schedule shell actions (verified table/API/command; no automations created).
  If authorized, one automation could run the supervisor tick instead of an OS
  task. Do not use both automation and OS task for duplicate scheduling.
- Project supervisor: `docs/research/persistence/supervisor.py` (stdlib-only,
  local API + read-only SQLite). It checks active state, inbox, local jobs,
  quota meters/restarts, goal state, user pause, locks/cooldowns/circuit breakers,
  and can send a concise synthetic continuation or `/goal resume` only with
  `--act` (+ `--resume-goal` for goal). Default is dry-run.

## Prepared installation (requires explicit approval; NOT executed)

1. Ensure Node/OpenCode background service starts at logon via Task Scheduler:
   `opencode service start` (use full path
   `C:\Users\abdul\AppData\Roaming\npm\opencode.cmd`). Do not expose server publicly;
   keep localhost.
2. Create a Windows Task Scheduler task running the supervisor periodically
   (every 1 minute; lock prevents overlap) or persistent loop. Example (prepared,
   not run):
   ```powershell
   $python = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
   $script = 'C:\GitHub\scrabble\docs\research\persistence\supervisor.py'
   $action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`" --session ses_d47d01ddfffeEXHWg4vEEtkNag --project-dir C:\GitHub\scrabble --action tick --act --resume-goal" -WorkingDirectory 'C:\GitHub\scrabble'
   $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 1)
   Register-ScheduledTask -TaskName 'Mitsake-Research-Supervisor' -Action $action -Trigger $trigger -Description 'Mitsake autonomous research supervisor (local only)' -RunLevel Limited
   ```
   Plus separate task at logon/startup to run `opencode.cmd service start` first.
   (Alternative: one loop task `--action loop --interval 45`; lock prevents two.)
3. Verify with `Start-ScheduledTask`/`Get-ScheduledTaskInfo`, then inspect
   `docs/research/persistence/EXECUTION_STATE.json`, `EXECUTION_METRICS.jsonl`,
   and `supervisor.log`. Stop with `--action pause` or `--action stop` (user
   control file respected) before disabling task.
4. Machine sleep/restart: schedules resume after wake/logon; keep server on
   localhost. Do not modify OS sleep settings without approval. If machine is off,
   no inference runs; supervisor acts on next tick.
5. Alternative native automation scheduling (optional, after approval): create an
   automation via `/automation` or API with interval action running supervisor
   tick; verify payload schema before creation; do not create duplicate OS task.

## Recovery boundaries

- Terminal closure: background service continues; supervisor task independent.
- OpenCode crash/restart: server may restart via service task; native goal pauses
  with restart reason; supervisor detects paused transient goal and resumes via
  verified `goal resume` command when `--act --resume-goal`.
- Provider/quota outage: supervisor checks `/api/experimental/usage/limits`
  (`limited` flags/reset times); waits, does not send futile prompts, allows
  local jobs to continue; never pays/uses unauthorized provider.
- Machine restart: task/service startup required; active local simulation
  process may be lost; supervisor must not blindly relaunch benchmark without
  verifying result artifacts/process identity; state file records next action.

## Activation record (2026-12-26; historical session IDs below; current main session is `ses_d47d01ddfffeEXHWg4vEEtkNag`)

Authorized activation performed:
- Native goal resumed via verified API:
  `POST /api/session/ses_d4ffcf811ffexxDHtXQbn6hjwu/command
  {"name":"goal","text":"resume"}` -> HTTP 204; goal status `active`,
  rounds `1/50`, same boot, same model `opencode-go/deepseek-v4.1-flash#high`.
  Pending persistence directive was delivered; session active; no duplicate
  thread/controller.
- Scheduled task registered under current user (non-admin, `Interactive` logon;
  `schtasks /Create` succeeded; root `Register-ScheduledTask` needed admin and was
  not used):
  - Task name: `\Mitsake-Research-Persistence`
  - Action: `C:\GitHub\scrabble\docs\research\persistence\scheduled_tick.cmd`
  - Wrapper runs venv Python `supervisor.py` with:
    `--session ses_d47d01ddfffeEXHWg4vEEtkNag --project-dir C:\GitHub\scrabble
    --action tick --act --resume-goal --allow-goal-resume --renew-goal-limits
    --ensure-service --opencode-cmd C:\Users\abdul\AppData\Roaming\npm\opencode.cmd
    --opencode-config-dir C:\Users\abdul\.config\opencode`, then hourly
    `operations_report.py --write --min-interval-seconds 3600`; output appended to
    `docs/research/persistence/scheduler.log`. No secrets in task args.
  - Triggers: minute repetition (one-time start 2026-12-26 09:20, interval PT1M,
    no end) + AtLogOn for `ABDULLAH_PC\abdul`.
  - Settings: MultipleInstancesPolicy IgnoreNew; battery start/stop allowed;
    RestartOnFailure 3x/PT1M; default execution limit; add supervisor lock.
  - Verification: `schtasks /Run` twice -> Last Result `0`; scheduler.log recorded
    `ACTIVE_RESEARCH`/`session_running` and `last_action: none`; no duplicate
    prompt or experiment; state/metrics updated; main session active.
- OpenCode server supervision: wrapper passes `--ensure-service`; supervisor
  checks local API and runs verified `opencode.cmd service start` (wrapper sets
  OPENCODE_CONFIG_DIR/XDG dirs) only when API is unreachable. Healthy-path check
  verified (`service_recovery.available=true, attempted=false`). Server-down
  restart path remains **untested live** (not disrupted); mock/test covers healthy
  no-op only. Global machine environment for service autostart is handled by task
  wrapper/`opencode.cmd`, not a separate server task.
- Quota-aware waiting: supervisor checks `/api/experimental/usage/limits`; goal
  paused with quota reason waits while `limited:true`, resumes via `/goal resume`
  once allowance available and not limited; unavailable limits -> waits/provider
  recovery. Round-limit pause (`Reached the limit of N rounds`) renews via
  supported `/goal resume` only with `--renew-goal-limits`; user-paused goal
  (`Paused by the user`) is never auto-resumed (tested in mock). No counter
  tampering, no paid fallback.

## Pause / resume / disable / remove (exact)

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
$sup = 'C:\GitHub\scrabble\docs\research\persistence\supervisor.py'
# Pause automatic supervision (does not pause running session by itself):
& $py $sup --action pause --reason "manual pause"
# Resume after pause:
& $py $sup --action resume
# Full user stop (supervisor will not auto-continue until resumed):
& $py $sup --action stop --reason "user stop"
# Also pause native goal if needed: /goal pause in the thread, or API:
# POST /api/session/<id>/command {"name":"goal","text":"pause"}
# Disable/enable task:
schtasks.exe /Change /TN "Mitsake-Research-Persistence" /DISABLE
schtasks.exe /Change /TN "Mitsake-Research-Persistence" /ENABLE
# Remove task completely:
schtasks.exe /Delete /TN "Mitsake-Research-Persistence" /F
```

Remaining limitations: task is `Interactive` logon mode (non-admin registration);
it runs when the user account is logged on. After a machine reboot without logon,
it waits for logon; no admin/elevation used. To make it run logged-off would need
an authorized admin/S4U decision. OS sleep settings were not changed; machine
sleep prevents inference until wake. Server-down startup path is designed/verified
for command safety but not stress-tested live.

## Not done / requires approval

No administrator elevation, no sleep/power setting change, no global plugin
config change besides the existing auto-fallback, no automation created, no
external service/port exposure.

## Git synchronization integration (2026-12-26)

The existing `\Mitsake-Research-Persistence` task wrapper
(`scheduled_tick.cmd`, still minute-triggered) now also invokes
`docs/research/workflow/git_sync.py --action sync --min-interval-seconds 1800`.
The script itself enforces the 30-minute cadence, overlap lock, policy/compliance
validation, fast-forward-only push, bounded transient retries, halted stop
conditions, and local state/log under `%LOCALAPPDATA%\Mitsake\git_sync\`.
No new scheduled task/automation/service or model inference was created. See
`docs/research/workflow/GIT_SYNC_POLICY.md` for authorization/branch/stop rules
and dashboard visibility. Corrected policy (2026-12-26): `main` is protected and
automatic sync NEVER pushes `main`; only `develop`, `harness/*`, and explicitly
designated `research/*` branches may be pushed.
