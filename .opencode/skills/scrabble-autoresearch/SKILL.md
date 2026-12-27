---
name: scrabble-autoresearch
description: >-
  Repo-local bounded research loop for Mitsake/NWL23 work. Use whenever the
  agent is asked to research, auto-research, run unattended cycles, pick the
  next experiment, or continue TASK.md / AGENT_CURRENT.md. This is the
  replacement for third-party ClawCorp autoresearch (that repo 404s; it is not
  installed). Do not use for champion default edits, seed reuse, or converting
  a closed diagnostic in place into confirmation/promotion games (use a new
  stage-appropriate route: exploration/development probe or prospective
  preregistered confirmation).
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

Read `docs/research/METHODOLOGY.md` first. Live next work is whatever `TASK.md` + `AGENT_CURRENT.md` name, interpreted through the stage-aware methodology. **Exploration and mechanism development** may run bounded, explicitly labeled local diagnostic probes (frozen/public positions, local fixtures, local diagnostic seeds, informal games/oracles) without formal preregistration, statistical-power gates, production timing compliance, or official seed reservation; they never reserve/consume official ledger blocks, never claim strength/confirmation, and must record provenance and uncertainty. **Confirmation** (including official/Macondo panels used for strength claims) requires a new prospective preregistration, fresh official seed block from `docs/plan/benchmark-seeds.md`, matched conditions, and audits; **promotion** retains all `champion-promotion` gates. If the named slice is explicitly diagnostic-only, do not run an official/confirmatory panel or default change for it; a separately scoped exploration/development probe is allowed when it does not disrupt active work or integrity boundaries. Do not retune an unchanged failed configuration on the same cohort; materially different reconsideration or complement/architecture exploration is permitted with a recorded material difference. Never reuse official `CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / `RETIRED_STOP` blocks or enable production defaults unless promotion is authorized.

## Bounded cycle (stage-proportional)

1. Load `AGENT_LOAD_RULES.md` then `AGENT_CURRENT.md`; read `docs/research/METHODOLOGY.md`, `CONSTRAINTS.md`, named checkpoint, and `git status`; never reset/clean/stash.
2. Label stage (exploration / mechanism_development / confirmation / promotion). Generate competing hypotheses/observations before detailed historical conclusions; retrieve history selectively. Treat prior failures as candidate/cohort/condition-scoped, not automatic mechanism exhaustion; do not merely repeat an unchanged failed configuration.
3. Route:
   - source/integration → `research-to-implementation`
   - search/attribution/profile → `search-diagnostics`
   - heuristic keep/revert pre-screen → `engine-performance`
   - official/confirmatory Macondo/Quackle matches → `match-experiment` + `engine-strength` + `opponent-analysis`
   - default change → `champion-promotion` (stop unless authorized)
   - exploration/discovery/reconsideration → `interdisciplinary-algorithm-discovery` / `scientific-brainstorming` / `scientific-critical-thinking` selectively.
4. Use stage-proportional design: exploration/development adapt probes and use lightweight stage records (no confirmation prereqs); confirmation preregister/freeze candidate, controls, analysis, stopping rule, and use fresh independent official seeds; never tune/peek on confirmation. Promotion uses existing correctness/regression/native/timing/adoption gates.
5. Run **only** what the active route allows. Stop at the first integrity failure; keep privileged-information diagnostics explicitly isolated. Missing metrics are failures for a confirmation claim, not wins; exploratory observations may be incomplete but must state uncertainty. Do not revert solely for a pre-existing baseline test failure (`CONSTRAINTS.md` exception).
6. Record artifacts under `ai-vault-scrabble/AI_Vault/` (named path) and the appropriate stage record (`docs/research/reliability/records/` templates; append `RESEARCH_LOG.md`/`EXPERIMENTS.jsonl` when a confirmation/experiment closes or a stage transition occurs). Preserve unexpected observations for follow-up. Update checkpoint + `AGENT_CURRENT.md` when routing changes. Comms: packet/concise summaries only for verdicts/routing; no narrative spam.

If LOOP remains ACTIVE and `TASK.md` / `AGENT_CURRENT.md` already name the next action, continue that action without asking. Do not wait for the user to type continue. LOOP stays ACTIVE until an owner/task file says otherwise.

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
