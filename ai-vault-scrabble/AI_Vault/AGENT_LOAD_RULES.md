---
title: Scrabble Agent Load Rules
audience: agent
agent_load: default
---

# Scrabble agent load rules (L0)

**Principle:** storage ≠ retrieval. Full history stays in vault + `tasks/archive/`; bootstrap loads the **smallest sufficient** set to execute the current `LOOP`.

## Bootstrap

Load the live route plus **named** evidence the current task needs. Prefer the smallest sufficient set; there is **no** file-count or character-count cap that forbids reading further named specs, preregs, or source when the next action is still unclear.

| Default skip on bootstrap | `tasks/archive/plan-nwl23-phases-historical.md`, `tasks/archive/todo-nwl23-m118-m204-completed.md`, `COMMS_PROTOCOL.md` (task track), `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, bulk `experiments/*` grep, `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md` |

## Read order (task track)

When root `TASK.md` or `AGENT_CURRENT.md` has an ACTIVE `LOOP` (todo/plan LOOP strings are supporting and may be stale):

1. **Root `TASK.md`** (current-phase header first) + **`AGENT_CURRENT.md`** (slim routing). Stale `LOOP|…` strings in `tasks/todo.md` / `tasks/plan.md` do not override these. Optional map: repo-root `AGENTS.md` (auto-loaded by Cursor; do not also paste it)
2. **This file** — skip list + on-demand map (skim once per session)
3. **`CONSTRAINTS.md`** — floor + pytest gate table
4. **`tasks/todo.md`** — supporting plan: `LOOP|...` line + **`## Phase … (active)`** only (ignore `## No open phase` unless `TASK.md` / `AGENT_CURRENT.md` open a LOOP)
5. **`tasks/plan.md`** — supporting snapshot: header + **Operational snapshot** only (do not load `tasks/archive/plan-*` unless debugging)
6. **Checkpoint** named in `AGENT_CURRENT.md` (plus further named evidence if the task requires it)
7. **`git status`** + `git rev-parse --short HEAD` (shell, not markdown)

**Engine cwd:** `mitsake/` for pytest, `maturin develop`, and `scripts/*.py`.

**Skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md` — TDD commands + experiment floor (load if not already attached).

**Comms:** `.cursor/rules/scrabble-comms.mdc` is always applied — do not load `COMMS_PROTOCOL.md` unless a packet field is ambiguous.

## Current owner mission override

Read docs/plan/mitsake-integration-efficiency-mission.md as the active directive. Playing strength against serious opponents under fair game clocks takes priority. The previous three-family slate and two-in-a-row rule are suspended for this phase. Prior frozen protocols, seed exclusions, correctness and adoption gates remain binding. CURRENT_STATE/NEXT_ACTIONS and archived routing are historical evidence, not active queues.
## Legacy vault track

No ACTIVE LOOP in `TASK.md` / `AGENT_CURRENT.md` → `COMMS_PROTOCOL.md` + `CURRENT_STATE.md` + `NEXT_ACTIONS.md` + latest checkpoint (see `scrabble-comms.mdc`). Stale `CLOSED` / `BLOCKED_ON_RIGHTS` strings in `tasks/plan.md` do not halt other valid work.

## On-demand map (named files by need; load what the task requires)

| Need | Load |
| --- | --- |
| Phase spec / impl | `docs/spec/SPEC-<phase>.md`, `IMPL-*.md` linked from todo header |
| Ladder roadmap / owner gates | `docs/spec/SPEC-mitsake-ladder-supremacy.md` |
| Seeds / opponents | `docs/plan/benchmark-seeds.md`, `benchmark-opponents.md` |
| Rung / ladder table | `AI_Vault/S4_ladder_state.md` |
| Equity floor | `STRENGTH_CROSS_DISCIPLINE_NOTES.md` (equity-floor section) |
| Rung 12 disposition | `experiments/EX-139-142_nwl23_level5_disposition.md` |
| Prereg / results pattern | Neighboring `EX-###_*_preregistration.md` in `experiments/` |
| Research discipline | `AI_Vault/DEVELOPMENT_IMPROVEMENT_PROTOCOL.md` if present; else `AI_Vault/README.md` |
| Engine / pytest / scripts | **`mitsake/`** (not this tree) |
| Completed task bodies | `tasks/archive/todo-*.md` |
| Old plan narratives | `tasks/archive/plan-nwl23-phases-historical.md` |
| Session narrative archive | `session_checkpoints/` (named in `AGENT_CURRENT` only unless tracing history) |
| Pre-slim routing diary | `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md` (`agent_load: skip`) |
| Context map / compaction | `docs/context/README.md`, `docs/plan/ai-context-compaction.md` |
| Experiment id → path | `docs/context/catalog-ids.jsonl` (grep one id; never bootstrap the whole file) |

## Frontmatter contract (vault + tasks)

| `agent_load` | Meaning |
| --- | --- |
| `default` | May load when the row above matches |
| `optional` | Only when task explicitly references the path |
| `skip` | Historical / archive — never bootstrap |

## Maintainers: when a phase completes

1. Move task bodies to `tasks/archive/todo-<phase>-completed.md` (`agent_load: skip`).
2. Keep `tasks/todo.md` to header + one summary paragraph per completed phase + **`## No open phase`** stub.
3. Move long plan narrative to `tasks/archive/plan-nwl23-phases-historical.md` (append); keep `tasks/plan.md` snapshot + phase index.
4. Update `AGENT_CURRENT.md` + one checkpoint.
