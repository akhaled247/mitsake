# Persistence plugin and native mechanism audit (2026-12-26)

No executable plugin or external daemon was installed or activated. Verified
installed OpenCode: v2.6.7.

## Recommended primary controller

**Native OpenCode `/goal` + native `/automation` if user approves configuration,
with the project-local deterministic supervisor as the restart/quota/idle
fallback.** Native goal already handles same-session idle continuation with
reviewer verdicts, preserves session/model/cache, and is built for DeepSeek.
The missing piece is resuming paused goals after server restart/quota reset and
running without the terminal; native goal deliberately pauses on restart. Native
automations persist in SQLite but are not configured. Project supervisor
(`docs/research/persistence/supervisor.py`) is lightweight, stdlib-only, uses
documented HTTP APIs/SQLite read-only, and requires no executable plugin install.

Do not install multiple continuation controllers. If native automation is later
authorized to run the supervisor, do not also register an OS task for the same
actions (one scheduler only; supervisor lock also prevents duplicates).

## Candidate audit

| Candidate | Revision / version | Compatibility | Findings | Decision |
| --- | --- | --- | --- | --- |
| Mte90/opencode-auto-resume | repo `b302571ab05d8d9e036f41b351cbe2fd855258c3`, v1.2.18, GPL-3.0-or-later | README supports OpenCode v2 (`plugins` array, requires 2.0.5+); depends `@opencode-ai/plugin` latest; many v2 tests | Detects stalled streams (~180s no chunks), dead streams, tool-call-as-text, done-claim with open todos, hallucination/tool loops, rate limits; same-session `session.prompt`/`synthetic(resume:true)`; maxRetries=3, lifetimeMaxContinues=9, stopPatterns/activeUserWindow/cooldown; Node/bun build; no paid services; complex 100s of test files. Could complement native goal for stream stalls but overlaps continuation on idle/done claims and would be a second controller; GPL-3.0 license must be reviewed before adopting. | **Not installed.** Useful reference/optional future stall-only watchdog with explicit authorization; do not run alongside native goal + supervisor blindly. |
| ByBrawe/opencode-loop | repo `e61755ded671f4cab9c94f4be55f6c6d27ef4f32`, package 0.7.0 (README says published 0.6.10) | Native OpenCode 2 plugin contract; installer scripts modify config; optional `opencode-loopd` daemon | Idle-safe `/loop` scheduler, timers, watch/stop conditions, verification/checkpoints, background daemon; overlapping continuation/scheduling with native Goal/Automations; installer writes global config and daemon; Windows desktop command caveats. | **Reject for primary** (duplicate controller, heavier dependency/daemon); no install. |
| DukeLog/opencode-watchdog | repo `460a02398509ed0bbef4d5dfc3713bc43ad5ec1b`, v0.3.4, MIT | Requires OpenCode >=2.3.0, Node >=20, zero package dependencies | Reports silent/repeating background shell commands and stalled subagents to the agent; does not kill/act by default; wakes idle session when watched work stalls; sleep-aware; backoff/caps; safety-first. | **Optional complement only** (monitoring, not continuation); not needed now because supervisor monitors local job tables; not installed. |
| sndrgrdn/opencode-autoresearch | repo `612ea6c46093d68d099c20e45838be729f95028e`, v0.1.2, MIT | V1-era plugin tools (`@opencode-ai/plugin` >=1.0), bun, zod; custom tools init/run/log/keep/discard | Experiment tool loop, not session persistence/continuation; interactive setup; overlaps project-local scrabble-autoresearch/EXPERIMENTS.jsonl; would require tool integration and bun. | **Reject** for persistence; not installed. |
| @prevalentware/opencode-goal-plugin | v0.1.114, MIT, opendock listing | Works OpenCode V1+V2, but plugin README explicitly says OpenCode 2.2.1+ includes native `/goal` and recommends built-in for most users; plugin useful for V1/configurable budgets/history/checkpoints | Its own README warns pause/remove prior goal plugin before native to avoid overlapping `/goal` commands/continuation behavior. | **Reject** (redundant with native goal; overlap risk). |
| @felipejesus/openloop | npm v0.1.1, MIT, repo `felipepiresdejesus/openloop` | Dependencies `@opencode-ai/plugin`/sdk ^1.2.24 (V1-era), Node >=18; described "Ralph Loop plugin with automatic continuation until completion" | Fresh-context loop style; V1 SDK dependencies; no evidence of OpenCode 2.6.7 verified compatibility; overlaps native goal/autoresearch; not maintained-verified here. | **Reject** (unverified V2 compatibility, duplicate continuation, fresh-context less cache-friendly). |
| Native OpenCode Goal/Automation | OpenCode v2.6.7 built-in | Installed/verified | Goal same-session continuation, maxRounds 50, stalls 3, wait 30m, pauses on restart, resume command; Automations SQLite-backed one-shot/interval/cron/MCP event, prompt/script/shell; no GPT-only persistent mode for DeepSeek | **Primary continuation mechanism.** Keep native goal active/resumed; optional native automation for scheduling supervisor after approval. |

## Unresolved limitations / approval items

- Native goal auto-resume after server restart is deliberately disabled; requires
  `/goal resume` (supervisor can send verified command when authorized).
- Native goal has maxRounds 50 / 3 stalls / 30-minute background wait limits; long
  research still requires supervisor to resume or re-arm after bounded stops.
- Automatic compaction/context preservation verified; goal persists across
  compaction but not across restart active state.
- Installing any third-party plugin/daemon, registering OS scheduled tasks,
  changing sleep/startup settings, or editing global plugin config requires
  explicit user authorization. None performed.
