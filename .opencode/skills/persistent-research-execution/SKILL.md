---
name: persistent-research-execution
description: >-
  Persistent execution and fault-recovery policy for unattended Mitsake research.
  Use for continuation decisions, idle/stalled session diagnosis, native OpenCode
  goal/automation behavior, supervisor operation, quota waiting, compaction or
  restart recovery, duplicate-work protection, OS scheduling, and operational
  monitoring. Keeps research running until explicit user stop without paid
  fallback or duplicate controllers. Supplements AGENTS.md/CONSTRAINTS.md and
  the research, context, and reliability skills.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-26"
---

# Persistent research execution (Mitsake)

Maintain continuous productive computational research until explicitly stopped.
Continuous research does not require continuous token generation while local
computations run. Never confuse process uptime with productive research.

## Verified native persistence and actual causes

See `docs/research/persistence/TERMINATION_DIAGNOSIS.md` and
`PERSISTENCE_PLUGIN_AUDIT.md`. OpenCode v2.6.7 has built-in `opencode.goal`:
`/goal <objective> | pause | resume | clear`, same-session idle reviewer verdicts
`done|continue|blocked|paused|wait`, hidden synthetic continuation on `continue`,
max 50 rounds, 3 stalled rounds, 30-minute wait cap, state persisted per session
(SQLite KV), **pauses on server restart** (`boot` mismatch) and does not
auto-resume; per-session storage means forks/children do not inherit goals.
`/goal resume` API command verified:
`POST /api/session/<id>/command {"name":"goal","text":"resume"}`.
OpenCode Automations exist (SQLite-backed one-shot/interval/cron/MCP events;
prompt/script/shell actions; `/automation` and `/api/experimental/automation`)
but none configured; OpenAI "Persistent" variant is GPT-specific and not
available for DeepSeek. Observed main stop cause: server restart paused native
goal; earlier another session paused on free usage limit; with goal paused,
normal assistant finish->idle stops research. No continuation plugin installed.
Do not claim unsupported GPT persistent-mode behavior.

## Single continuation controller

Prefer native `/goal` for normal same-process idle continuation. Do **not**
install multiple continuation controllers or enable a fresh-context Ralph loop.
Optional native automation may schedule the project-local supervisor **instead
of** an OS task, not both. Project-local deterministic fallback:
`docs/research/persistence/supervisor.py` (stdlib only; uses documented local
API + read-only SQLite; no LLM calls, no external network). It:
- targets the existing main session; preserves model/reasoning/session/cache;
- checks user control, active status, inbox, running jobs, quota limits/resets,
  native goal state, checkpoint freshness;
- dry-run by default; actions require `--act`; goal resume also needs
  `--resume-goal --allow-goal-resume`;
- uses exclusive lock, pending-inbox/cooldown/window dedupe, bounded retries,
  exponential backoff, and circuit breaker; respects pause/stop;
- waits on active local jobs instead of injecting duplicates; never kills
  processes; records state/metrics/recovery history.
`--action pause|resume|stop` writes `USER_CONTROL.json`; explicit user pause/stop
overrides automatic continuation.

## Completion distinctions

Distinguish: (1) individual experiment done; (2) individual implementation done;
(3) research phase done; (4) temporary inability to proceed; (5) explicit
user-requested termination. **Completing an experiment/implementation/phase does
not complete the research program.** After each experiment: record results;
update persistent research state; evaluate remaining hypotheses; select the next
valuable experiment; continue autonomously. If backlog is exhausted, run
strategic synthesis and generate new evidence-based hypotheses. Do not invent
busywork/meaningless experiments just to stay active. Only explicit user stop
(`--action stop`/`USER_CONTROL.json` stopped) or a verified true objective
completion with user confirmation ends the program.

## Durable execution state machine

State file: `docs/research/persistence/EXECUTION_STATE.json`; metrics:
`EXECUTION_METRICS.jsonl`; user controls: `USER_CONTROL.json`; checkpoint:
`docs/research/SESSION_CHECKPOINT.md`. Logical states:
- `ACTIVE_RESEARCH`: session running and making progress; native goal active.
- `WAITING_FOR_COMPUTATION`: idle/busy while valid local job/process runs.
- `READY_TO_CONTINUE`: idle, no pending work, continuation appropriate.
- `COMPACTING`: context compaction/recovery in progress (cooperate; checkpoint).
- `RECOVERING`: transient error/paused goal/restart recovery in bounded retry.
- `WAITING_FOR_PROVIDER`: provider unavailable/transient upstream failure.
- `WAITING_FOR_QUOTA_RESET`: authorized allowance/rate exhausted; wait reset.
- `PAUSED_BY_USER`: user paused; never auto-continue until resumed.
- `BLOCKED_REQUIRING_USER`: genuine user decision needed/circuit open/complete.
- `STOPPED`: explicit user stop; do not resume automatically.

Record current state, session id, active experiment, last verified progress,
running processes/job ids, next action, checkpoint mtime, recovery history,
counters. Only transition on observable evidence; a quiet session is not a failed
session.

## Event-driven continuation

When main session is idle: confirm active turn actually finished; check user
pause/stop; check running local experiments/jobs; check pending result or inbox;
check quota/provider; read durable research state/checkpoint; decide whether
useful work can proceed; resume existing session only if appropriate. Use this
concise continuation prompt (do not inject full protocols):
> Resume the existing autonomous research from its current checkpoint. Preserve
> active experiments, apply the established research and reliability protocols,
> and execute the next evidence-supported action. Do not stop merely because an
> individual experiment or research phase has completed.
Prefer same-session native goal/continuation to preserve model, provider,
reasoning effort, system/tool definitions, conversation prefix, and cache. Avoid
unnecessary context reconstruction/resets; only rebuild minimal state from
checkpoint when session unrecoverable.

## Stall recovery, watchdog, quota

Distinguish idle from busy-stalled: inspect session active status, token/step/
message activity, tool execution, job table/progress files, recent errors,
checkpoint age. Do not classify a long simulation as stalled just because output
is quiet; use process identity, progress artifacts, expected durations. Natural
DeepSeek High thinking is not a dead stream; do not abort indiscriminately.
Supervisor reports busy-no-activity conservatively and never auto-aborts.
Watchdog: native OpenCode events preferred; lightweight local status checks
(default ~30-60s local-only, no LLM) as fallback; no inference merely to check
liveness. Recoverable inference failures: record, bounded exponential backoff,
preserve session, resume from last verified state; only supported abort-and-resume
if genuinely wedged and safe (never active tools/simulations). Quota: distinguish
temporary throttling from exhaustion; use `/api/experimental/usage/limits`
`limited`/`resetsAt`; wait, preserve checkpoint, let local computations continue,
do not repeat doomed requests; never buy credits/paid fallback/unauthorized creds.
If quota telemetry unavailable, conservative backoff and document limitation.

## Duplicate protection and bounded recovery

Use exclusive supervisor lock (`supervisor.lock`, stale detection); verify PID
alive safely; no multiple supervisors/tasks for same session; no duplicate
continuation for same idle event (pending inbox + cooldown + hourly cap); never
control BTW/unrelated sessions; respect user stop; idempotent recovery; before
relaunching an experiment check original process/job/result artifacts. Bounded
retries per failure; record category; increase delay; preserve validated
baseline; quarantine incomplete changes; switch strategy; escalate only for
genuine user decision. Prevent endless identical errors/prompts/tool calls;
circuit breaker after max consecutive failures; don't remove safety limits.

## OS persistence and active computation

Current OS: Windows 11 Pro; OpenCode background service (`opencode service
start|status`) runs at localhost; no OpenCode scheduled task auto-start found;
sleep/power/startup not modified. OS-level autostart/periodic supervisor task is
**prepared only** in `docs/research/persistence/OS_PERSISTENCE.md`; requires
explicit user authorization. Never expose server publicly. Keep simulations
decoupled from model session: record process id, experiment id, exact command,
output path, checkpoint, completion condition, resource limits; verify process
identity; do not terminate/relaunch duplicate workloads during compaction/restart.
On machine restart, inspect artifacts/exit markers before relaunching anything.

## Operational monitoring and validation

Track: agent uptime, productive time, waiting-for-computation/quota time,
unexpected termination count/causes, automatic continuation count, recovery
success rate/latency, duplicate incidents, context resets, cache efficiency,
allowance use, experiments completed, validated improvements. Keep raw
evidence in state/metrics files; avoid excessive model-facing status logs.

Validation via `docs/research/persistence/test_supervisor.py` (mock local API; no
real model/session disturbance): covers normal turn/idle recovery, dry-run
vs act, duplicate active/inbox suppression, paused transient goal resume command,
quota waiting, running-job waiting, user pause, live lock. Additional controlled
tests may cover provider failures/backoff/circuit breaker/stale PID/restart at
safe boundaries; never disrupt active main research to test recovery.

## Activation and precedence

Load this skill for: continuation/idle diagnosis, native goal/automation
decisions, supervisor operation, quota/provider waiting, compaction/restart
recovery, duplicate-work questions, OS scheduling, and operational reviews. It
supplements `scrabble-autonomous-research` (what to investigate),
`continuous-context-management` (how to preserve inference efficiency), and
`deepseek-research-reliability` (how to verify). `AGENTS.md`/`CONSTRAINTS.md`/
`TASK.md`/`AGENT_CURRENT.md` and formal gates win. Do not install executable
plugins/OS services/change sleep settings/restart main without explicit user
authorization. No paid inference.

Exact commands/paths: `docs/research/persistence/README.md`,
`TERMINATION_DIAGNOSIS.md`, `PERSISTENCE_PLUGIN_AUDIT.md`, `OS_PERSISTENCE.md`,
`supervisor.py`, `test_supervisor.py`.
