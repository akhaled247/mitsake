---
name: scrabble-gated-dev
description: >-
  Scrabble repo constraint-gated loop and TDD: live engine route from TASK.md
  + AI_Vault/AGENT_CURRENT.md + AGENT_LOAD_RULES; CONSTRAINTS.md gates;
  mitsake pytest and EX discipline. Use for NWL23 ladder work, strength
  panels, vault experiments, or when running
  /constraint-gated-development-loop on this project.
---

# Scrabble gated dev (mitsake)

Thin project binding for constraint-gated development + TDD. **Load `ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md` first.** Subordinate to root `AGENTS.md`, `CONSTRAINTS.md`, and `TASK.md`.

## Layout

| Path | Role |
| --- | --- |
| `mitsake/` | Engine: `scrabble_engine`, `scrabble_native`, `scripts`, `tests` |
| `ai-vault-scrabble/AI_Vault/` | Agent memory only (experiments, checkpoints) |

## Bootstrap (task track)

**Live engine route** is root `TASK.md` + `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` + `AGENT_LOAD_RULES.md`. `tasks/plan.md` and `tasks/todo.md` are supporting / stale snapshots — they do **not** override the live route.

0. `TASK.md` + `AGENT_LOAD_RULES.md` + `AGENT_CURRENT.md`
1. `CONSTRAINTS.md`
2. `tasks/todo.md` (active phase only; supporting)
3. `tasks/plan.md` (snapshot; supporting)
4. Checkpoint from `AGENT_CURRENT.md`
5. `git status` + short `rev`

## Loop body

Build in **`mitsake/`**; vault artifacts under **`ai-vault-scrabble/AI_Vault/`**; coupled changes allowed; register formal comparisons before invocation. When an experiment measures or closes a hypothesis, record verdict, metrics/uncertainty, provenance, and artifact path in `RESEARCH_LOG.md`. Docs-only work does not require a log update. **No candidate selected** is a selection-and-prereg task, not a halt. Diagnostic no-games / no-official-seed limits are **route-scoped**; a new preregistered route may authorize them. This session implements Python, data, tests, and Rust/Go when it is the Cursor agent.

## TDD (working dir **`mitsake`**)

Use **`.venv\Scripts\python.exe`** under `mitsake` (or repo `mitsake/.venv`). After Rust changes: `.\.venv\Scripts\maturin develop --release`.

Focused pytest (`-k`) is for inner iteration. Before retaining, committing, or promoting, run the **route-required** checks in `CONSTRAINTS.md` (full mitsake pytest/native gate unless the baseline-failure exception applies). Do not require that full suite on every exploratory step. Do not revert a candidate solely for a failure already present on the frozen baseline. Route-specific diagnostics stay as preregistered.

| When | Command |
| --- | --- |
| Focused | `.\.venv\Scripts\python.exe -m pytest tests/ -k <expr> -q` |
| Gate | `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |
| Native parity | `$env:SCRABBLE_NATIVE=1; .\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |

Panels: `mitsake/scripts/run_strength_panel.py`, `ex043_macondo_panel.py`.

## Exit

Checkpoint + `AGENT_CURRENT` + `DONE|...` per `scrabble-comms.mdc`. Constraint-gated loop exit still follows root `AGENTS.md` (plain-language summary when DONE/HALTED).
