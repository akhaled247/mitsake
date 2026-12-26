# Verified OpenCode context, cache, compaction, and allowance mechanisms

Inspected installed version: **OpenCode v2.6.7** (Windows CLI/service, service
data under `C:\GitHub\opencode-free-setup\data\opencode`). This file records what
was actually verified from the live server, installed binary/DB, and matching
official docs on 2026-12-25. Do not treat provider internals not exposed here as
guaranteed.

## Model and context limits

- Active model: `opencode-go/deepseek-v4.1-flash` variant `high`
  (canonical catalog ID `deepseek-v4.1-flash`, release 2026-12-14 / 1214).
- Verified from local `/api/model` and OpenCode Go model catalog:
  - `limit.context = 1,000,000` tokens
  - `limit.output = 384,000` tokens
  - capabilities: tools, structured output, temperature/top_p/top_k, reasoning
    efforts `low`, `high`, `max`; `supportsSystemUpdates: true`;
    `effort_updates: false` (effort changes can alter the whole request).
- Live context usage endpoint reports `window.limit = 1,000,000`,
  `window.compactionTrigger = 850,000`, `window.reserve = 150,000`. The 15%
  buffer matches OpenCode's default compaction setting (`buffer: "15%"`).
- At inspection the main session measured `752,131` tokens (`estimatedTotal
  754,421`, ~75.4%) with compactionCount 0; side session measured `212,541`
  (changes over time — use `CONTEXT_STATE.md` / dashboard, not this paragraph).

## Context usage + prompt inspection APIs (local server)

Service URL/password are in `C:\GitHub\opencode-free-setup\state\opencode\service.json`
(read locally only; never expose credentials). Authenticate with Basic
`opencode:<password>` or use `opencode api`.

- `GET /api/session/{id}` — model, session token aggregates, cost, title, location.
- `GET /api/experimental/session/{id}/context/usage` — verified fields:
  - `throughSeq`, `compacted`, `compactionCount`, `estimatedTotal`
  - `window`: `measured` (latest prompt tokens), `limit`, `compactionTrigger`,
    `reserve`, `lastOutput`, `lastReasoning`, `model`
  - `cache`: `last` / `session` `{input, cacheRead, cacheWrite}`, `misses`
  - `buckets`: active context token totals by category (`shell`, `reasoning`,
    `files`, `chat`, `codemode`, `skills`, `agents_local`, `baseline`, etc.)
  - `prompt`: system/tool source breakdown with tokens/chars
  - `steps`: latest 200 step records (`prompt`, `input`, `output`, `reasoning`,
    `cacheRead`, `cacheWrite`, `delta`, tool/label)
- `GET /api/experimental/session/{id}/context/raw` — ordered wire-slot index
  (system/tools/messages) with category/role/title/chars/tokens/offset.
- `GET /api/session/{id}/context` — active projected messages (large; avoid
  dumping it into model context).
- Local SQLite `opencode.db` read-only contains full session messages with
  timestamps and per-assistant `tokens`; use this for rolling 1h/5h/24h/7d
  aggregation. `event` table was empty; history beyond 200 steps is not in the
  context-usage `steps` array.
- `GET /api/session/active` — which sessions are currently running.

## Token, reasoning, and cache semantics (verified)

Per assistant message stored by OpenCode:
`tokens = {input, output, reasoning, cache: {read, write}}`, `cost` (0 for
included Go usage).

- `input` = **uncached** prompt tokens for that request.
- `cache.read` = cached prompt tokens read; `cache.write` = cache write tokens
  (observed 0 on this provider/path).
- Latest prompt/window `measured` equals `input + cache.read + cache.write`
  (verified numerically against context usage).
- Weighted cache hit rate = `cacheRead / (input + cacheRead + cacheWrite)`.
  Never average per-request percentages unweighted. Session totals in RPC/DB
  aggregate the same fields; use the formula over the desired period.
- `reasoning` is reported separately from `output` in OpenCode's schema (e.g.
  `output: 977, reasoning: 1625`). Do not assume one is a subset of the other.
- `opencode stats --json` aggregates local sessions/project and tools; it is not
  the subscription allowance meter.
- `cost = 0` reflects included Go usage; provider list prices do not equal Go
  allowance accounting. Docs: Go responses report per-request counted amount in
  `opencode.allowance`; that field was not present in inspected local DB/API/log
  records — do not fabricate it.

## Historical reasoning and prompt construction

- OpenCode retains historical assistant reasoning blocks in the active wire
  context for this provider. Verified via `context/raw`: category `reasoning`
  parts appear as `messages[i].content[0]` for assistant messages, and
  `context/usage` buckets include `reasoning` tokens (e.g. ~50k tokens over 59
  items in the side session at inspection). Plan for reasoning growth.
- Skill discovery: project `.opencode/skills/<id>/SKILL.md` (plus `.opencode/skills (formerly .agents/skills)`
  compatibility). At each model step OpenCode advertises skill id/name/description
  only; `skill` tool loads the Markdown body into the conversation. Newly
  installed skills were discovered live in the running session (verified).
  Repeatedly loading a skill or loading unrelated skills adds context.
- System prompt includes harness prompt, model identity, codemode, skill
  guidance, project instruction files (`AGENTS.md`), environment, temp dir, and
  current **date** (small volatile block). Editing `AGENTS.md` changes the system
  prompt; ordinary source-file edits do not affect the prompt unless read/tool
  output is rendered or an instruction file changes.
- Prompt caching is provider-managed; OpenCode docs say cache breakpoints/format
  and lifetime are provider/format dependent and no lifetime is sent by default.
  Observed on Go/DeepSeek: high `cache.read`, zero `cache.write`, `misses` small.
  Exact TTL/cache routing internals are not exposed locally; do not promise TTL.

## Compaction (OpenCode v2, installed behavior + docs)

- Compaction is **on by default** (`compaction.auto: true`), replacing older
  conversation with a summary while keeping recent conversation
  (`compaction.keep.tokens` default **15,000**) plus `buffer: "15%"` free space.
  For a 1M window this yields the observed 850,000 trigger and 150,000 reserve.
- `compaction.background: true` default: summary is written ahead of time
  (~60k tokens before threshold; on small windows at most halfway from the last
  response); held in memory only and lost on restart; falls back if conversation
  grows/changes; not used right after model switch or cache-lifetime break.
- Summary request reuses the normal request's prompt cache. After compaction the
  context is `[system][summary][recent 15k][pending work]`; the older prefix is
  replaced, so the new prompt does not equal the old cached prefix. Plan for a
  cache-prefix rebuild after compaction; summary creation itself can reuse cache.
- Compaction is lossy; structured summary covers objective, requirements,
  decisions, completed/active work, blockers, next moves, relevant files. In
  retained recent conversation, long tool outputs are shortened and attachment
  data replaced with short descriptions (during compaction).
- Manual compaction: `openapi api post /api/session/<id>/compact --data '{}'`
  (runs at next safe point before waiting prompts; accepts idempotency `id`).
  Compaction while running is steering; repeated requests merge. `compaction.auto:
  false` still allows manual compaction.
- Too-long provider rejection: OpenCode auto-recovers once by compacting/retrying;
  a second rejection returns an error. Providers may optionally use native
  provider-side compaction; not configured/verified for this Go path.
- V2 does **not** use V1 tail-turn/pruning behavior; no separate automatic
  tool-output pruning was observed in the active context (large shell outputs
  remain in buckets until compaction or explicit handling). Tool-output
  management is therefore the agent's responsibility.
- Earlier messages remain stored on disk even when no longer sent after
  compaction. Checkpoint files are the durable source of truth.

## Allowance / subscription telemetry

- Live endpoint `GET /api/experimental/usage/limits` (location-scoped) returns:
  `workspace {id,name,usageURL}`, `go {rolling, weekly, monthly}` each
  `{percent: 0..100, limited: bool, resetsAt: ms}`, and `budgets`.
- Docs semantics: paid Go models share one allowance; the **rolling 5-hour limit
  is 20% of monthly allowance** (window starts at first use, lasts five hours);
  **weekly limit is 50%** of monthly allowance and resets Monday 00:00 UTC;
  **monthly** resets on billing cycle. Switching models draws from the same
  allowance. Each model's monthly limit varies by model.
- Snapshot at 2026-12-25 inspection: rolling 4%, weekly 1%, monthly 0%,
  `limited: false`; exact reset timestamps returned in dashboard (`resetsAt` UTC).
  Treat `percent` as reported meter utilization; exact rounding is provider-defined.
- Per-request `opencode.allowance` is documented for Go responses but was not
  found in inspected local DB/API/log fields. Track aggregate meters over time in
  `CONTEXT_METRICS.jsonl`; projections from snapshot deltas are approximate and
  require >=2 snapshots. Never buy credits or enable paid fallback.
- Unavailable/unsupported locally: direct context-message pruning/masking API,
  safe single-message deletion (revert stages file effects; avoid for routine
  context management), provider cache TTL inspection, hidden native compaction
  details for this path, per-request allowance retrieval.

## Local monitor

`docs/research/context_dashboard.py` (stdlib-only, local-only) collects all
available metrics into `CONTEXT_STATE.md` / `CONTEXT_METRICS.jsonl` and prints a
compact dashboard. It never calls an LLM or external network and never edits
engine/session state.
