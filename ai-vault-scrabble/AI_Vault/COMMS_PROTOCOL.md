---
title: Communication protocol v1
audience: agent
agent_load: skip
---

# Communication protocol v1

Token-minimal, loss-resistant status between Cursor sessions and external reviewers. **Canonical definitions live here.** Cursor rule `.cursor/rules/scrabble-comms.mdc` points agents here; do not duplicate the full schema in chat.

## Relation to other vault docs

| Doc | Role |
| --- | --- |
| `README.md` | Research preflight, git safety, identifier types |
| `DEVELOPMENT_IMPROVEMENT_PROTOCOL.md` | What to measure, when not to change defaults |
| `MEMORY_SCHEMA.md` | `D-###`, `EX-###`, artifact fields |
| **This file** | Compact message schema, loading order, handoff packets |
| `AGENT_LOAD_RULES.md` | **Task track** bootstrap caps + on-demand map (NWL23 / `tasks/todo.md`) |

If this protocol and another vault file disagree on *research* rules, follow the vault decision log and preregistrations. If they disagree on *message format*, follow this file.

## Context loading (session start)

**Task track** (active initiative in `tasks/todo.md`): follow `AGENT_LOAD_RULES.md` + `.cursor/rules/scrabble-comms.mdc` — **do not** load this full protocol on bootstrap.

**Legacy vault track** — load only:

1. This protocol (`COMMS_PROTOCOL.md`).
2. `CURRENT_STATE.md`.
3. `NEXT_ACTIONS.md`.
4. Latest file in `session_checkpoints/` (by date in filename).
5. `git status`, current branch, `git rev-parse HEAD`.

Then load task-specific experiment notes, source, or audits **on demand**. Do not reread the full vault by default. On conflict, investigate latest authoritative evidence; record resolution in `DECISION_LOG.md` or the session checkpoint.

## Message envelope

One logical packet per block. No greeting. No repeated project background already in the vault.

**Syntax:** `TYPE|id|status|fields...`

- **id:** stable task id (e.g. `EX-015`, `B-003-fix`, `session-19-comms`).
- **status:** `ok`, `partial`, `blocked`, `FAIL` (operation failed), or `?` (unknown).
- **Fields:** `key=value` pairs separated by `;`. Repository-relative paths. Quote values only if they contain `;` or `|`.
- **Sentinels:** `?` = unknown; `na` = not applicable; `FAIL` = failed gate or operation. Never conflate them.
- **PASS:** use only when a named gate in `gates=` or project checklist was explicitly checked.

### Types

| TYPE | Purpose |
| --- | --- |
| `REQ` | Task or request |
| `ACK` | Interpreted task + scope |
| `STAT` | Progress or result (mid-session) |
| `ASK` | Blocking question for a human |
| `DEC` | Decision record |
| `ERR` | Failed or invalid operation |
| `DONE` | Session handoff (external reviewer entry point) |

### Schemas

**REQ** — `REQ|id|goal=...;scope=...;gates=...;budget=...`

**ACK** — `ACK|id|plan=...;risk=...;needs=...`

**STAT** — `STAT|id|state=...;evidence=path#section;metrics=...;risk=...;next=...`

**ASK** — `ASK|id|blocker=...;options=...;recommend=...`  
Ask only when user input is genuinely required; otherwise pick the safest reversible option and proceed.

**DEC** — `DEC|id|decision=ADOPT\|REJECT\|INCONCLUSIVE\|INVALID;why=...;evidence=...;default=unchanged\|updated`

**ERR** — `ERR|id|stage=...;error=...;impact=...;recovery=...`

**DONE** — `DONE|id|result=...;decision=...;tests=...;experiment=...;artifacts=...;next=...;src=...`

## Stable labels (glossary)

Use only these short keys inside `metrics=` and tables unless this section is extended in a commit:

| Key | Meaning |
| --- | --- |
| `n` | Number of paired games (or trials), integer |
| `ctrl` | Control arm label (settings string) |
| `trt` | Treatment arm label |
| `paired_d` | Paired mean Δ spread (trt − ctrl); **positive favors treatment** |
| `CI95` | 95% confidence interval for `paired_d`, format `lo,hi` |
| `WDL` | Wins-draws-losses, format `W-D-L` |
| `wall_ratio` | treatment wall time / control wall time |
| `rev` | Git commit SHA at run time |
| `dirty` | `true` if uncommitted changes present; else `false` |
| `snap` | Snapshot directory or manifest path |
| `exit` | Process exit code |
| `pytest` | `passed,failed,skipped` counts |

Distinguish **fact** (file, command output), **hypothesis** (`HY-###`), **observation** (measurement), **decision** (`D-###` + ADOPT/REJECT/INCONCLUSIVE).

## Token rules

1. Do not repeat vault context already in `CURRENT_STATE.md` or the latest checkpoint.
2. Reference evidence: `ai-vault-scrabble/AI_Vault/experiments/EX-015_paired_trial_samples_results.md#decision`.
3. Decision-relevant metrics in messages; full logs stay in artifacts.
4. **Tests:** command, config env vars, `exit`, pass/fail/skip counts, artifact path if log captured.
5. **Experiments:** `n`, `ctrl`, `trt`, `paired_d`, `CI95`, `WDL`, `wall_ratio`, decision; link JSON path.
6. **Source identity:** `rev` + `dirty` + optional `snap` or file checksum when tree is dirty.
7. Exact units and sign conventions; never bare `+X` without stating what moved and which sign wins.
8. No new abbreviations per session beyond this glossary.
9. Compact tables OK; do not restate the table in prose.
10. Omit routine narration (“I will now inspect…”).
11. Never omit blockers, failed tests, protocol deviations, or material uncertainty to save tokens.
12. Do not dump long tool output in chat; store and summarize.
13. Do not shorten commands, hashes, or paths below reproducibility.

## Research handoff (end of session)

Required when source, tests, results, or decisions changed:

- Source identity (`rev`, `dirty`, `snap` if dirty).
- Test evidence (command + counts + exit).
- Experiment evidence when applicable.
- Updated `CURRENT_STATE.md`, `NEXT_ACTIONS.md`.
- New dated checkpoint under `session_checkpoints/` (delta vs previous checkpoint, not full history).
- Append bullet to `SESSION_LOG.md`.
- **`DONE` packet** pointing to authoritative artifacts.

External reviewers use `DONE` only; request `evidence=path#section` for more detail, not a full vault resummary.

### Loop exit report (owner)

Constraint-gated loops (e.g. `tasks/prompt-s2-constraint-gated-loop.md`) must end the **chat handoff** with a human block in addition to `DONE`:

- **Plain language summary** — lead with the verdict; short paragraphs or bullets; key metrics scannable; **mean spread always with 95% CI** (artifact `spread_ci95`); explicit “not claiming”.
- **What you should do next** — 3–5 numbered actions (who decides vs agent); one line on what **unblocks** if HALTED.

Template, style notes, and examples: `tasks/loop-exit-report-template.md`. Checkpoints may link there; the owner should see both sections in the agent’s final reply.

## Validation examples (parseable)

### 1 — Successful test run

```text
STAT|pytest-session18|ok|state=tests_pass;evidence=na;metrics=cmd=python -m pytest -q --tb=line;exit=0;pytest=134,0,1;env=SCRABBLE_NATIVE=0;rev=5365d37c90b3f7c6a443c2c637227797fca8c586;dirty=true;next=na
```

### 2 — Inconclusive experiment

```text
DEC|EX-015|ok|decision=INCONCLUSIVE;why=CI95 includes zero and all games changed spread;evidence=ai-vault-scrabble/AI_Vault/experiments/EX-015_paired_trial_samples_results.md;default=unchanged;metrics=n=40;ctrl=legacy;trt=pair_trial_samples;paired_d=29.95;CI95=-13.4,73.3;WDL=19-0-21;wall_ratio=?
DONE|EX-015|ok|result=match_complete_no_adoption;decision=D-017 REJECT adoption;tests=pytest 134,0,2 skip native;experiment=INCONCLUSIVE see DEC|EX-015;artifacts=ai-vault-scrabble/AI_Vault/experiments/EX-015_search_vs_heuristic_control_2026-10-13.json,ai-vault-scrabble/AI_Vault/experiments/EX-015_search_vs_heuristic_treatment_2026-10-13.json;next=preregister HY-016 or EX-016 CRN;src=rev=5365d37c90b3f7c6a443c2c637227797fca8c586;dirty=true;snap=ai-vault-scrabble/AI_Vault/experiments/research_snapshot_2026-10-13_session18_2026-10-13_152528/
```

### 3 — Failed test

```text
ERR|pytest-native|FAIL|stage=test;error=AssertionError opening count 8 vs 872;impact=blocks native path;recovery=fix B-004 cache token and rerun;metrics=cmd=SCRABBLE_NATIVE=1 python -m pytest -q --tb=line;exit=1;pytest=111,1,1;rev=dc410ac
STAT|pytest-native|FAIL|state=tests_fail;evidence=ai-vault-scrabble/tests/;metrics=exit=1;dirty=true;next=fix root cause before match
```

(`status=FAIL` on the line marks the operation failed; `pytest=` still uses numeric pass,fail,skip when the runner finishes.)

### 4 — User-blocking ambiguity

```text
ASK|challenge-penalty|blocked|blocker=WESPA V5.1 challenge penalty not chosen;options=see ai-vault-scrabble/AI_Vault/WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md;recommend=do not implement until human picks;metrics=gate=challenge_impl;value=na
```

Sentinel check in example 4: `value=na` (not applicable until decision), not `?` (unknown measurement) or `FAIL`.

## Handoff token estimate (not measured)

| Pattern | Rough size | Notes |
| --- | --- | --- |
| **Before** (narrative checkpoint + chat recap) | ~800–1500 tokens | Repeats git state, EX-015 numbers, pytest narrative, next steps in prose |
| **After** (`DONE` + delta checkpoint + vault pointers) | ~250–450 tokens | One `DONE` line + checkpoint delta; details in linked files |

Estimate assumes external reviewer reads `DONE` and one checkpoint, not full `CURRENT_STATE.md`. Actual savings depend on model tokenization and how much chat history was duplicated.

## Version

- **v1** — 2026-10-13 — initial install (session 19 comms). Schema changes require a dated bump in this file and a one-line `CHANGELOG.md` entry.
