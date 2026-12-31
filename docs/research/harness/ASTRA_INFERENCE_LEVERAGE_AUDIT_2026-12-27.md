# Astra inference-leverage audit and support improvements

**Date:** 2026-12-27. **Scope:** local deterministic support and orchestration
only; no engine/default/seed/session edits, no new dependencies, no subagents,
no paid services. **Trace evidence:** aggregate audit in
`evaluation/astra_trace_audit_2026-12-27.json`, derived from the active Astra
Codex rollout; raw prompts/tool outputs were inspected but not copied here.

## 1. Observed burden in Astra's actual trace

Snapshot at 19:19 UTC over the active Astra session (18:49–19:19 UTC):

- **100 `exec` tool calls**, **723,029 output characters**, mean **7,230 chars/call**,
  **10 calls over 15,000 chars**. A single exec call often batched several
  shell/read/git/python operations, so the following category counts overlap.

| Trace pattern | Calls matching | Output chars |
| --- | ---: | ---: |
| Orchestration CLI/log handling | 15 | 131,637 |
| Source/symbol search (`rg`, `Select-String`, file lists) | 37 | 345,311 |
| Git history/diff/status | 39 | 325,055 |
| File reads (`Get-Content`, reads) | 62 | 664,560 |
| Inline Python/runpy evaluations | 46 | 348,228 |
| Codex usage/rate-limit extraction from rollout | 3 | 44,562 |
| Support-request file/CLI work | 8 | 63,340 |

Concrete examples: repeated `Get-Content messages.jsonl -Tail`, raw-file
discovery via `rg --files`, `Get-Content -Skip/-First` slices of `search.rs`,
`fast_endgame.rs`, `native_bridge.py`, `agents.py`, repeated `git log/status/
diff/show`, and lambda-style inline Python for usage and JSON accounting.

The trace archive also contains **18,454 candidate artifact files** under the
named artifact roots (vault experiments, discovery, reliability records,
handoff requests, scripts).

## 2. Implemented changes (reusing existing tools)

### 2.1 Incremental orchestration retrieval

`docs/research/tools/orchestrate.py` (existing bridge, extended):

- Every log event now carries a monotonic `seq`; `events --role
  orchestrator|developer --after-seq <n> --limit N` returns only events after a
  cursor, plus `next_seq` and `has_more`.
- JSON event output truncates long summaries/text to `--max-chars` (default
  500) unless `--full` is supplied, preventing polling payloads from ballooning.
- `wait --thread ... --after-seq <n>` waits for a reply newer than the cursor
  instead of returning an already-processed historical reply.
- `status` reports `last_seq`. The orchestration README documents the
  cursor-based workflow.

This directly replaces repeated raw tailing of `messages.jsonl`; full summaries
remain available via `thread` and artifacts.

### 2.2 Lightweight branch-aware source graph

`docs/research/tools/code_nav.py` (new, stdlib only):

- `index --scope core|engine|all|<path>` builds a local metadata cache
  (`docs/research/tools/index/code_symbols.json`, ignored/rebuildable): Python
  AST definitions/imports + best-effort Rust declaration/block scanner.
- `symbol <name> [--rev REV] [--scope ...]` finds definitions (Python
  functions/classes; Rust functions/structs/enums/traits/impl-parented methods).
- `refs <name> [--rev]` returns bounded word-boundary references with path:line
  and definition markers; `--rev` uses `git grep`/`git show` so historical or
  branch revisions work without checkout.
- `context <name>` returns bounded raw source snippets around definitions plus
  nearby references (path:line anchors preserved; optional `--rev`).
- `changed [--base REV] [--scope ...]` maps changed line hunks to changed
  symbols and includes untracked source files.

Measured on this repository: **193 files / 2,772 symbols** in default `engine`
scope; cached queries take ~0.4–0.9 s (cold index build ~1.6–2 s); output is
typically one line for `symbol`, ~0.4 KB for `refs`, and ~5.5 KB for one
`context` with refs — far smaller than the multi-call raw reads it replaces
while still showing original source lines. `scripts` sources are available via
`--scope all` or an explicit path.

### 2.3 Consolidated Git change briefing

`docs/research/tools/harness_support.py changes`:

- One call returns branch/HEAD/dirty state, recent commits, working diff stat,
  staged stat, changed files, untracked files, and (with `--symbols`) changed
  source symbols.
- Bounded lists and optional `--json`; raw `git diff/show` remains available
  whenever full patches are needed.

### 2.4 Auto-refreshed research artifact/evidence indexes

- `harness_support.py artifacts --query <regex> [--since ...] [--kind ...]`
  maintains a lightweight metadata index under
  `docs/research/tools/index/artifact_index.json` across named artifact roots.
  It auto-refreshes when directory structure/mtimes change (`--refresh` forces
  a full rescan), returns newest-first bounded rows with ID/mtime/size/path,
  and indexes **18,454 files** in this snapshot. Warm query ~0.6 s; metadata
  only, so content inspection uses original files or evidence tools.
- `research_evidence.py ensure_db` now computes a cheap source signature over
  its indexed inputs and auto-rebuilds the SQLite FTS index when sources change;
  queries no longer depend on remembering `build` after every new record.
- Existing `scientific_support.py briefing/card/reconsider/family` and
  `research_evidence.py search/related/closed/ledger` remain the content/evidence
  layer; their original cache/verification rules are preserved.

### 2.5 Compact token/usage extraction

`harness_support.py agent-usage [--rollout path]` reads a bounded tail of the
latest Codex/Astra rollout and returns only the latest token usage, thread
totals, context window, and rate-limit windows (~0.2 s, ~0.5–1.2 KB) instead
of repeatedly parsing multi-megabyte rollout files in inline Python.

### 2.6 Support-request lifecycle

`scientific_support.py request-next [--priority high] [--claim]` picks the next
pending request deterministically by priority then age, returns its full scope
and acceptance text, and optionally moves it to `running` atomically. Existing
`requests/request-show/request-update` remain the audit trail.

### 2.7 Documentation/exposure

- `docs/research/SUPPORT_MANIFEST.md` now exposes the new operations with
  `READY` status: incremental orchestration events, source symbols/graph, Git
  change briefing, artifact search, agent usage, and request-next/claim.
- `docs/research/orchestration/README.md` and `docs/research/harness/README.md`
  include the cursor/source/git/artifact/usage commands.
- `scientific_support.py capabilities` lists the new tools.

## 3. Verification

- New isolated tests: `test_code_nav.py` (3), additions to
  `test_harness_support.py` (3: changes/symbols, artifact auto-refresh, compact
  Codex usage), `test_research_evidence.py` (auto-refresh on changed sources),
  `test_scientific_support.py` (request-next claim), and incremental
  `orchestrate.py` cursor/wait test.
- All verification passes: `harness_eval.py` `all_ok=true` with **132 tests**
  (tools 64, discovery 37, foundation 13, context hygiene 6, workflow 12),
  autonomy evaluation 8/8, and context hygiene `ok=true`.
- `harness_support.py verify`: manifest valid (32 operations / 17 paths);
  `scientific_support.py verify`: 0 errors/0 warnings after `build`.
- `research_evidence.py build` refreshed the FTS index to 5,245 docs/189 seed
  rows; subsequent unchanged queries return without rebuilding. The automatic
  refresh test adds a new experiment/artifact and confirms the next query finds
  it.
- Direct smoke checks: symbol/refs/context work on current and `--rev HEAD`
  source; changed-symbol mapping works; artifacts query returns current files;
  usage output is compact; `research_evidence.py` rebuilds automatically when
  sources change.
- No production code, seed ledger, official experiment, active session, or
  restricted asset was modified.

## 4. Preservation and limitations

- **Originals remain inspectable:** `code_nav` returns path:line and raw bounded
  snippets; `changes` points to files/commits and full Git commands remain; all
  retrieval tools retain original paths/evidence links. No lossy summary is
  substituted for required technical investigation.
- **Heuristic Rust graph:** declarations/parents are brace/regex scanned, not a
  Rust compiler/LSP; macro-generated or unusual syntax may be missed. Python
  uses `ast` but is not a type checker. This is a navigation aid, not proof.
- **Scope defaults:** `engine` excludes `mitsake/scripts` to keep cold builds
  small; use `--scope all` or a path when script symbols matter.
- **Metadata vs content:** `artifacts` indexes path/ID/mtime/size only; use
  `research_evidence.py` FTS or `scientific_support.py` cards for content.
- **Cache freshness:** artifact cache refreshes on directory changes and has
  `--refresh`; in-place edits that do not change directory metadata may require
  `--refresh`. `research_evidence` signature covers its indexed source set, not
  every possible file in the repository; `scientific_support.py build` remains
  explicit for its larger derived bundle.
- **Remaining inline reasoning:** bespoke statistical/counterfactual scripts
  still require developer reasoning or new task-specific deterministic tools;
  generic JSON aggregation was not added merely to hide research-specific logic.
- **No causal allowance claim:** the trace is descriptive, not a controlled
  before/after benchmark of Astra's inference spend. The tools remove concrete
  repeated operations and reduce bounded payload sizes; actual usage benefit
  should be observed in subsequent Astra activity.
