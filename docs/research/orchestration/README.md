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

## Experiment tree (branching portfolio)

`docs/research/orchestration/experiment_tree.json` is a durable planning skeleton
for branching experiments by priority area. The CLI is bookkeeping only: it
never edits engine code, runs experiments, or changes defaults.

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'

& $py docs\research\tools\experiment_tree.py validate --json
& $py docs\research\tools\experiment_tree.py summary --json
& $py docs\research\tools\experiment_tree.py frontier --json
& $py docs\research\tools\experiment_tree.py next --json          # preview next work item
& $py docs\research\tools\experiment_tree.py next --claim --json  # mark one proposed item running
& $py docs\research\tools\experiment_tree.py tree

# Add a proposed child branch under an existing parent (ROOT or experiment id)
& $py docs\research\tools\experiment_tree.py add --parent E04 --id E05 `
  --area early_midgame_eval --title "..." --hypothesis "..." --branch-reason "..." --gate "..."
# Record a decision/result and attach artifacts
& $py docs\research\tools\experiment_tree.py update --id E05 --status fail `
  --summary "..." --artifact docs/research/discovery/...
```

Statuses: `proposed`, `running`, `success`, `fail`, `inconclusive`, `stopped`,
`blocked`, `excluded`. Priority areas and target idea weights are fixed in the
tree (`early_midgame_eval` P1 45%, `opponent_response` P2 20%,
`search_architecture` P3 15%, `opening_policy` P4 10%,
`eval_infrastructure` P5 7.5%, `endgame_exact` P6 2.5%).

**Owner policy (2026-12-28):** preserve every `proposed` node. Planning passes
may add or refine branches, but must **not** prune, stop, or supersede existing
proposed ideas on judgment—the decision tree and execution evidence validate or
invalidate candidates. Only executed-node outcomes (or explicit owner-approved
integrity/redundancy evidence) change a node out of `proposed`; the earlier
planning supersession was reversed (400 proposals restored).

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

## Deterministic experiment lifecycle (2026-12-29)

Mechanical node work is scripted so agent sessions only handle mechanism design,
non-trivial coding, and judgment. See
[`../harness/EXPERIMENT_LIFECYCLE_PROTOCOL.md`](../harness/EXPERIMENT_LIFECYCLE_PROTOCOL.md):
`experiment_brief.py --node <ID>` (compact fresh-session brief),
`prepare_node.py` (fresh local seeds/prereg/hashes), `run_experiment.py
--background` (no model polling), `complete_node.py --verdict` (tree update,
canonical result JSON, auto-rendered closeout/handoff, explicit-path commit,
reply), and `run_queue.py` (batch Tier 0/1 screens). Keep orchestration messages
compact: message IDs, node IDs, verdict paths, and one-line summaries; do not
paste artifacts, full trees, or logs into directives.

