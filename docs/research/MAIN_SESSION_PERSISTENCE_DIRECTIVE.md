# Main-session persistence directive (queued 2026-12-26)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu`.
Queued message id: `msg_2b2dfa5470016emZIWTfSPTQ0R` (queued 2026-12-26; main was idle, inbox pending=1; no wake/restart).
Delivered on activation: 2026-12-26 after authorized `/goal resume`; inbox emptied,
goal active rounds 1/50, main session running; no duplicate turns observed.
Mechanism: OpenCode 2.6.7 session inbox `POST /api/session/<id>/synthetic`
with `resume:false` (non-interrupting; queued for next safe turn).

## Directive text

Persistent execution protocol installed. Do not create a new thread, reset, or
discard current work. Diagnosis: native `/goal` is paused because an OpenCode
server restart occurred while it was active; normal turn completion then leaves
the session idle. At your next safe boundary, load the project-local skill
`persistent-research-execution` via the `skill` tool (exact path:
`.opencode/skills/persistent-research-execution/SKILL.md`). Follow its state
machine and completion distinctions: finishing an experiment, implementation, or
phase does not finish the research program; record results, update state, select
the next evidence-backed action, and continue. Native `/goal` handles same-session
continuation but pauses on restart/quota; resume it when authorized (`/goal
resume` or `docs/research/persistence/supervisor.py --session <id> --action tick
--act --resume-goal --allow-goal-resume`). The supervisor is dry-run by default,
uses the same session/model/cache, respects user pause/stop, waits for running
jobs and quota limits, and prevents duplicate continuation. Do not duplicate
active jobs/experiments or run multiple controllers. Do not install executable
plugins, register OS tasks, change sleep/startup settings, or enable paid
inference without explicit user authorization. Details:
`docs/research/persistence/`.
