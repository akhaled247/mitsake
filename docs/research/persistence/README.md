# Persistent execution toolkit

- Skill: `.opencode/skills/persistent-research-execution/SKILL.md`
- Diagnosis: `TERMINATION_DIAGNOSIS.md`
- Native/plugin audit: `PERSISTENCE_PLUGIN_AUDIT.md`
- OS plan: `OS_PERSISTENCE.md`
- Deterministic supervisor: `supervisor.py` (stdlib-only, local API + read-only
  SQLite, no LLM calls, no external network)
- Runtime state: `EXECUTION_STATE.json`, `EXECUTION_METRICS.jsonl`,
  `USER_CONTROL.json` (created on tick/pause/resume), `supervisor.lock`
- Unattended Git synchronization: `docs/research/workflow/git_sync.py` (30-minute
  throttle inside the existing persistence task wrapper; pushes only designated
  `develop`/`harness/*`/explicitly listed `research/*` branches; `main` is
  protected and never auto-pushed; state/out-of-repo logs in
  `%LOCALAPPDATA%\Mitsake\git_sync\`; policy in
  `docs/research/workflow/GIT_SYNC_POLICY.md`)
- Tests: `test_supervisor.py` with mock local OpenCode API (no real model calls)

## Supervisor usage

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
# read-only status/dry-run (safe):
& $py docs/research/persistence/supervisor.py --session ses_d47d01ddfffeEXHWg4vEEtkNag --action status
# single supervised tick (dry-run unless --act):
& $py docs/research/persistence/supervisor.py --session ses_d47d01ddfffeEXHWg4vEEtkNag --action tick --act --resume-goal
# continuous loop (do not run on main until approved):
& $py docs/research/persistence/supervisor.py --session ses_d47d01ddfffeEXHWg4vEEtkNag --action loop --interval 45 --act --resume-goal
# user controls:
& $py docs/research/persistence/supervisor.py --action pause --reason "manual"
& $py docs/research/persistence/supervisor.py --action finish_current --reason "finish current job then stop"
& $py docs/research/persistence/supervisor.py --action resume
& $py docs/research/persistence/supervisor.py --action stop --reason "user stop"
```

Default action `tick` aims to be safe: no action without `--act`; respects user
pause/stop; refuses duplicate prompts when active/inbox pending; waits for quota
limits and running local jobs; bounded retries/circuit breaker.

## Activation status (2026-12-26)

**Active.** Native goal resumed (status active, rounds 1/50, same DeepSeek High
model); pending persistence directive delivered; scheduled task
`\Mitsake-Research-Persistence` runs `scheduled_tick.cmd` every minute + at
logon (non-admin interactive user), verified exit 0 with no action while session
active. Supervisor telemetry: `EXECUTION_STATE.json`, `EXECUTION_METRICS.jsonl`,
`scheduler.log`; rolling report `OPERATIONS_SUMMARY.md` (hourly update by wrapper).
Post-activation live check: main active, goal active, inbox 0, model
`opencode-go/deepseek-v4.1-flash#high`, context ~733k (73%), weighted cache hit
~99.55%, allowance rolling/weekly/monthly 5%/4%/2% (not limited), compaction 2.

Pause/resume/disable/remove commands and limitations are in `OS_PERSISTENCE.md`
("Pause / resume / disable / remove"). Reminder: task uses Interactive logon mode
(non-admin) so reboot-without-logon waits for login; server-down startup
(`--ensure-service`) is implemented but not live stress-tested.
