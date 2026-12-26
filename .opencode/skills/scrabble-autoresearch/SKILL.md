---
name: scrabble-autoresearch
description: >-
  Repo-local bounded research loop for Mitsake/NWL23 work. Use whenever the
  agent is asked to research, auto-research, run unattended cycles, pick the
  next experiment, or continue TASK.md / AGENT_CURRENT.md. This is the
  replacement for third-party ClawCorp autoresearch (that repo 404s; it is not
  installed). Do not use for champion default edits, seed reuse, or converting
  a closed diagnostic in place into games (open a new preregistered route).
---

# Scrabble autoresearch (repo-local)

Not ClawCorp. Not an unlimited loop. Git follows root `AGENTS.md`.

## Authority (overrides this skill)

1. User query, `CONSTRAINTS.md`, `TASK.md`, `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`
2. `docs/plan/mitsake-integration-efficiency-mission.md`, `tasks/plan.md` / `tasks/todo.md` LOOP
3. Root `AGENTS.md` (including seed/benchmark text)
4. This skill, then other `.agents/skills/scrabble-*` skills
5. Third-party `.agents/skills/*` recipes (experimental-design, TDD, …) — never weaken repo gates

Never ask the owner for permission the mission already grants. Never ask them to edit files. One Cursor session at a time. If this session is that session, implement here (Python **and** Rust/Go). Do not spawn a second `agent` / `cursor-agent` / Cursor session.

## Current route (read first)

Live next work is whatever `TASK.md` + `AGENT_CURRENT.md` name. If **that named slice** is diagnostic-only, do **not** run games, Macondo panels, heuristic keep/revert runners, or official-seed reservation **for it**. **No candidate selected** is not a halt: select a distinct source-backed mechanism, preregister, update TASK/AGENT_CURRENT, then implement here. Next unused official seed **20299175** stays unused until a **separate** preregistered experiment names it. Do not retune closed NO_CANDIDATE knobs. Do not enable production dispatch/defaults unless `champion-promotion` is authorized.

## Bounded cycle

1. Load `AGENT_LOAD_RULES.md` then `AGENT_CURRENT.md`. Slim `tasks/todo.md` + `tasks/plan.md` snapshot + `CONSTRAINTS.md` + named checkpoint. `git status`; never reset/clean/stash.
2. Name **one** hypothesis. Do not repeat `RESEARCH_LOG.md` FAIL / NO_CANDIDATE / RETIRED_STOP ideas.
3. Route:
   - source/integration → `research-to-implementation`
   - search/attribution/profile → `search-diagnostics`
   - heuristic keep/revert pre-screen → `engine-performance`
   - Macondo/Quackle matches → `match-experiment` + `engine-strength` + `opponent-analysis`
   - default change → `champion-promotion` (stop unless TASK/AGENT_CURRENT authorize a default change)
4. Preregister before inferential collection. Freeze analysis. Development vs confirmation: pick budget on development clusters; confirm on fresh independent seeds; no peeking/tuning on confirm.
5. Run **only** what the active route allows. Stop at the first integrity failure. Missing metrics are failures, not wins. Do not revert solely for a pre-existing baseline test failure (`CONSTRAINTS.md` exception).
6. Record artifacts under `ai-vault-scrabble/AI_Vault/` (named path). Append `RESEARCH_LOG.md` when the cycle actually measured or closed a hypothesis. Update checkpoint + `AGENT_CURRENT.md` when routing changes. Comms: `.cursor/rules/scrabble-comms.mdc` (packets only for verdicts/routing).

One focused change per cycle (git/cycle accounting). If LOOP remains ACTIVE and `TASK.md` / `AGENT_CURRENT.md` already name the next action, continue that action without asking. Do not wait for the user to type continue. LOOP stays ACTIVE until an owner/task file says otherwise.

## Hard prohibitions

- No NASPA contact. No NWL23 cloud transfer (`mitsake/lexicons/nwl23.txt` and KLV2 stay local).
- Follow root `AGENTS.md`: commit only after the relevant fully verified gate and stage explicit cycle-owned files; never `git reset --hard`, `git clean`, amend, or `git add -A`; failure uses scoped revert.
- No unlimited loops, interactive setup wizards, or “reserve a familiar seed.”
- Never reuse `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` / forbidden blocks in `docs/plan/benchmark-seeds.md`. Never reuse `20298311`–`20298314`, `20298935`–`20298974`, M-958 `20299095`–`20299134`, M-959 `20299135`–`20299174`.
- No champion/default change without `CHAMPION_REGISTRY.md` + `DECISION_LOG.md` adoption criteria (`champion-promotion`).
- No Win Rate vs Macondo from heuristic screens. No claims from single-bundle `benchmarks/benchmark.py` alone.
- Do not import Quackle/Macondo/MAGPIE source into this repo.

## Git / tests

Engine cwd `mitsake/`. Interpreter `mitsake/.venv`. After Rust: `.\.venv\Scripts\maturin develop --release`. Route-required gate in `CONSTRAINTS.md` (full pytest unless baseline-failure exception). Native: `$env:SCRABBLE_NATIVE=1` then the same pytest. Rust: `cargo test` under `mitsake/scrabble_native` (`PYO3_PYTHON` = venv when embed fails). Greenfield: `engine/` cargo/go tests.
