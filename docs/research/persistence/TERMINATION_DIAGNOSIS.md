# Termination diagnosis (actual evidence, 2026-12-26)

Inspected installed OpenCode v2.6.7 (Windows 11 Pro), local service API, SQLite
`data/opencode/opencode.db`, logs/state, and main session
`ses_d4ffcf811ffexxDHtXQbn6hjwu` ("Mitake Dev with DeepSeek 1214").

## Demonstrated causes / findings

1. **Native `/goal` paused after OpenCode server restart (confirmed).**
   KV key `plugin:006f00700065006e0063006f00640065002e0067006f0061006c:session:ses_d4ffcf811ffexxDHtXQbn6hjwu`
   stores `status: "paused"`, `rounds: 0`, `maxRounds: 50`, and reason
   `"The server restarted while the goal was active"`. Once paused, the native
   idle hook no longer continues the session; subsequent assistant turns end
   with `finish=stop` and `session.idle`, and there is no controller to resume it.
2. **Earlier goal paused by provider/free usage limit (confirmed).**
   Older session `ses_d550d1356ffexsxdk8MpxDcbqk` goal state: `status: "paused"`,
   `rounds: 1`, reason `"The session failed: Free usage limit reached. Connect a
   provider or subscribe to OpenCode Go to keep going, or switch models."`
   Go path direct `opencode-go/deepseek-v4.1-flash` shows 13 successes / 0
   failures in auto-fallback plugin state; free model cooldowns exist. Allowance
   endpoint separately showed rolling/weekly/monthly meters; quota failure is a
   real pause cause when free fallback is used or included allowance is exhausted.
3. **Normal assistant-turn completion followed by idle when no active goal
   (confirmed).** Main session recent timeline has assistant `finish=stop` then
   `idle` after user prompts; with goal paused, nothing continues work.
4. **Background local work exists and must not be killed (confirmed).**
   `job` table contains a running shell job for the main session (M1451 Macondo
   panel command, started earlier); goal/harness can wait on background work
   (native wait verdict bounded ~30 minutes). A naive idle continuation would
   risk duplicate workloads; supervisor must check active jobs.
5. **Compaction succeeded.** Main session `context/usage` shows
   `compactionCount=1`, `compacted=true`, context ~47k/1M after compaction; no
   evidence of compaction failure in current record. Native goal persists in
   plugin storage across compaction, but server restart pauses it.
6. **No evidence in current record for:** hitting maxRounds (main rounds 0/50),
   3 stalled rounds, output-token limit, permission prompt, OS sleep, or
   application crash causing the main stop. No scheduled task exists for
   OpenCode (`Get-ScheduledTask *opencode*` empty); background service processes
   exist (`opencode service status` reports `http://127.0.0.1:28894`).
7. **No persistence plugin installed.** Global config has only auto-fallback
   plugin; no `.opencode/plugins`; no `.modulator/`; `/api/experimental/automation`
   returns `{"data":[]}`; no automation rows.

## Native capability verification (OpenCode v2.6.7)

- Built-in `opencode.goal` plugin; `/goal <objective> | pause | resume | clear`
  command registered (`GET /api/command` lists `goal` with description "keep
  working until an objective is met [pause|resume|clear]").
- Goal state persisted per-session in KV (`Goal.State`: id, objective, status,
  reason, rounds, maxRounds, stalls, boot, updatedAt). `maxRounds=50`,
  stall limit=3, wait-for-background-work cap=30 minutes (confirmed from binary
  strings/harnessnotes matching v2.6.6 source inspection).
- Reviewer runs same-session on idle (`GoalPlugin.idle` experimental hook) with
  verdicts `done|continue|blocked|paused|wait`; hidden synthetic continuation on
  `continue`. Goal explicitly pauses on server restart (`boot` mismatch) rather
  than auto-resuming; per-session storage means child/fork sessions do not
  inherit goal. `/goal resume` command body via API:
  `POST /api/session/<id>/command {"name":"goal","text":"resume"}` (schema
  verified in installed server docs/binary).
- Automations: native command `automation` exists; API GET
  `/api/experimental/automation` works (empty); SQLite `automation` table exists.
  Supported triggers/actions per OpenCode docs/harnessnotes: one-shot/interval/
  cron/pushed-MCP-event; prompt to session/new subagent, script, fixed shell;
  persists in SQLite and every server runs automation loop. No automation was
  created/activated here.
- OpenAI provider "Persistent" variant exists for GPT-6.3-Astra in 2.6.0+, not
  for DeepSeek/OpenCode Go; do not assume GPT-specific persistent mode.
- DeepSeek High is not blocked from native goal: main used `/goal` successfully
  (rounds/storage present); interruption was restart-pause, not model inability.
- Service management: `opencode service start|restart|status|stop|get|set` exists;
  background server runs separate from terminal; machine restart requires OS-level
  startup task/service (none installed currently).

## Immediate cause statement

The main session stopped because its native goal was paused by an OpenCode server
restart while active (and later simply idle after normal assistant turn
completion). There is no installed external controller to resume paused goals,
wake an idle research session, or wait out quota resets across restarts. Native
`/goal` handles normal within-process continuation well but deliberately does
not auto-resume across server boot changes.
