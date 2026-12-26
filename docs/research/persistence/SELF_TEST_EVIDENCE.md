# Persistence supervisor self-test evidence

Date: 2026-12-26. `test_supervisor.py` runs `supervisor.py` against a local
`127.0.0.1` mock OpenCode API and temporary read-only SQLite fixture in a temp
directory; no real model calls, no main-session actions.

## Mock tests passed (exit 0)

1. Idle/no goal: `status` -> `READY_TO_CONTINUE` planned `continue_session`;
   dry-run tick sends nothing; `--act` tick sends one synthetic continuation
   (`resume:true`), state -> `ACTIVE_RESEARCH`; active tick does not duplicate;
   pending inbox tick does not duplicate.
2. Paused transient goal (reason `The server restarted while the goal was
   active`): status -> `RECOVERING` planned `resume_native_goal`; `--act
   --resume-goal --allow-goal-resume` sends exactly
   `POST /api/session/ses_mock/command {"name":"goal","text":"resume"}` and does
   not also send a synthetic prompt.
3. Quota limited (`limited:true`): state `WAITING_FOR_QUOTA_RESET`, no send.
4. Running local job row: state `WAITING_FOR_COMPUTATION`, no send.
5. User pause control file: `PAUSED_BY_USER`, no send; resume clears control.
6. Live supervisor lock (existing PID alive): `skipped: lock`, no duplicate
   execution.

## Live read-only check (main session, no action)

`supervisor.py --session ses_d4ffcf811ffexxDHtXQbn6hjwu --action status` returned
(state read-only): `RECOVERING`, reason `goal_paused_transient:The server
restarted while the goal was active`, planned `resume_native_goal`;
goal paused rounds 0/50; active null; inbox pending 0; no running jobs; quota
meters not limited; context ~706,942/1M with compaction count 2; checkpoint
parsed. No action was taken on main; directive queued separately.

## Live activation verification (2026-12-26)

- Native goal resume command `POST /api/session/ses_d4ffcf811ffexxDHtXQbn6hjwu/command {"name":"goal","text":"resume"}` returned HTTP 204; persisted goal became `status=active`, `rounds=1/50`, model unchanged (`opencode-go/deepseek-v4.1-flash#high`); pending directive delivered, inbox emptied, main session `running`.
- Scheduled task `\Mitsake-Research-Persistence` created with minute + logon triggers via per-user `schtasks` (non-admin); manual `schtasks /Run` -> Last Result `0`; `scheduler.log` / `EXECUTION_STATE.json` show `ACTIVE_RESEARCH`, `last_action:none`, `service_recovery.available=true, attempted=false`; no duplicate prompt/job.
- Isolated production-binary pause/stop/resume controls tested on a temp state dir: `PAUSED_BY_USER`, `STOPPED`, then `ACTIVE_RESEARCH` after resume; main state untouched.
- Updated `test_supervisor.py` covers user-paused goal never auto-resumed, quota-paused waits while limited and resumes via `/goal resume` once allowance available, round-limit `Reached the limit of 50 rounds` requires `--renew-goal-limits`, ensure-service healthy no-spawn.
- Remaining untested live: OpenCode server-down restart via `--ensure-service`; OS reboot/logoff interactive task startup; machine sleep; not disrupted deliberately.

## Limitations

- Mock tests do not establish provider/OS restart behavior end-to-end; OS task execution was validated manually (exit 0), reboot/logged-off behavior not tested.
- Stalled-busy detection reports only (never auto-aborts) because long High reasoning/tool runs can be legitimate.
- Native goal maxRounds/stall limits mean long-term continuation across multiple goal episodes uses supported `/goal resume` renewal; supervisor handles round-limit renewal when authorized; no counter tampering.
- Task runs in Interactive logon mode under current non-admin user; after reboot without logon it waits for login. Server-down startup command implemented but not stress-tested live.
