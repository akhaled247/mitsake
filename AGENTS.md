# AGENTS.md

> Hard gates: [`CONSTRAINTS.md`](CONSTRAINTS.md). Do not duplicate them here.

## Navigation

- Down:
  - [`mitsake/AGENTS.md`](mitsake/AGENTS.md) — engine, pytest, native
  - [`ai-vault-scrabble/AGENTS.md`](ai-vault-scrabble/AGENTS.md) — vault, experiments, checkpoints
- Load rules: [`ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md`](ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)
- Current route: [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md)
- Compaction: [`docs/plan/ai-context-compaction.md`](docs/plan/ai-context-compaction.md)
- Context map: [`docs/context/README.md`](docs/context/README.md)

## What this repo is

Mitsake: strongest open-source Scrabble engine vs the Macondo ladder, then elite humans. Code lives in `mitsake/`. Evidence lives in `ai-vault-scrabble/`. Task SoT for open LOOP work is `tasks/todo.md` (do not bootstrap the whole file).

## Bootstrap (task track)

Max **6 files** / **~12k chars** before first edit. Order is in `AGENT_LOAD_RULES.md`. Skill: `.cursor/skills/scrabble-gated-dev/SKILL.md`. Never bootstrap `tasks/archive/`, `COMMS_PROTOCOL.md`, `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, or bulk `experiments/*`.

## Boundaries

- No champion **default** change without vault adoption criteria.
- No strength claim without experiment artifact JSON + results md.
- No secrets; no NASPA contact; no NWL23 cloud transfer.
- Never `git reset` / clean / stash unless the owner asks.
- Do not slim or rewrite `tasks/todo.md` / `tasks/plan.md` while a LOOP is ACTIVE unless the owner says so.

## Footguns

- `AGENT_CURRENT.md` is routing only. Diary bytes are in `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md`.
- Experiment `*.json` / `*.jsonl` / `*.log` are originals; they are index-excluded. Open a **named** path when needed.
- Nested `mitsake/ai-vault-scrabble/` is a duplicate tree — prefer repo-root `ai-vault-scrabble/`.
- Engine commands run from `mitsake/` with `mitsake/.venv`.
