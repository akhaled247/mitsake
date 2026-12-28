# Astra → DeepSeek orchestration bridge

This is a durable, local, stdlib-only communication channel for using **Astra
as orchestrator** and **DeepSeek (`rev2 Mitsake Development`) as developer**.
It complements the autonomous developer goal: Astra sends bounded directives
and questions; DeepSeek records concise replies with artifact pointers.

- Roles/session IDs: `docs/research/orchestration/roles.json`
- Append-only audit log: `docs/research/orchestration/messages.jsonl`
- CLI: `docs/research/tools/orchestrate.py`
- Default developer session: `ses_d47d01ddfffeEXHWg4vEEtkNag` (rev2)
- Local OpenCode service config: `C:\GitHub\opencode-free-setup\state\opencode\service.json` (override with `--service-json` or `OPENCODE_SERVICE_JSON`)
- No LLM/network calls outside localhost; no extra dependencies.

## Astra: send and follow up

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'

# Send a directive (default delivery=steer, resume=true)
& $py docs\research\tools\orchestrate.py send --thread T-001 --priority normal `
  --text "Evaluate the current revision of fast_endgame against the champion court; report paired MP delta, spread, timing, and whether a confirmation route is justified. Do not reserve official seeds without a prospective plan."

# Stored-only mode (for dry run or when the server is unavailable)
& $py docs\research\tools\orchestrate.py send --no-deliver --text "Draft a short proposal."

# Check replies / wait for one
& $py docs\research\tools\orchestrate.py pending --role orchestrator --thread T-001
& $py docs\research\tools\orchestrate.py thread T-001
& $py docs\research\tools\orchestrate.py wait --thread T-001 --timeout 900

# Incremental retrieval for polling loops (preferred over tailing messages.jsonl)
& $py docs\research\tools\orchestrate.py events --role orchestrator --after-seq 0 --limit 20 --json
& $py docs\research\tools\orchestrate.py wait --thread T-001 --after-seq <next_seq> --timeout 900 --json

# Retry a failed delivery
& $py docs\research\tools\orchestrate.py deliver --message-id <MSG-ID>
```

Delivery is via the local OpenCode `POST /api/session/<developer>/prompt` with
`delivery=queue|steer` and `resume=true`. The injected message includes the
message/thread IDs and the exact reply command. `steer` is the default so the
message is delivered before the agent's next model call even mid-work; pass
`--delivery queue` only when you deliberately want it held until the current
work finishes.

## DeepSeek: reply

Every delivered directive includes its `MSG-...` ID. Record the response (the
summary should be concise; put long evidence in artifacts):

```powershell
& $py docs\research\tools\orchestrate.py reply --message-id <MSG-ID> --thread T-001 `
  --status completed --summary "Paired delta ..., CI ..., max wall ...; no official seeds."
# optional: --status ack|blocked|failed, --artifact path1 --artifact path2
```

Replies are appended to the same log. If `orchestrator.session_id` is set in
`roles.json` (or `MITSAKE_ORCHESTRATOR_SESSION`), replies are also delivered as
synthetic notifications to Astra’s OpenCode session. Otherwise Astra polls
`pending --role orchestrator`, `thread`, or `wait`.

## Roles and optional notification

Edit `roles.json` to change session IDs or set an Astra session ID. Environment
overrides: `MITSAKE_DEVELOPER_SESSION`, `MITSAKE_ORCHESTRATOR_SESSION`.

## Boundaries

- This channel coordinates work; it does not override `AGENTS.md`,
  `CONSTRAINTS.md`, stage gates, seed/restricted-asset boundaries, or user
  authority.
- Messages are durable evidence, not hidden instructions; keep directives
  bounded and verifiable.
- The developer may answer `blocked` and request a decision rather than
  inventing scientific intent.
- The tool never edits engine source or promotes defaults.
