---
name: scrabble-gated-dev
description: >-
  Scrabble repo constraint-gated loop and TDD: tasks/plan.md + tasks/todo.md as
  SoT, CONSTRAINTS.md gates, mitsake pytest and EX discipline. Use for NWL23
  ladder work, strength panels, vault experiments, or when running
  /constraint-gated-development-loop on this project.
---

# Scrabble gated dev (mitsake)

Thin project binding for constraint-gated development + TDD. **Load `ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md` first.**

## Layout

| Path | Role |
| --- | --- |
| `mitsake/` | Engine: `scrabble_engine`, `scrabble_native`, `scripts`, `tests` |
| `ai-vault-scrabble/AI_Vault/` | Agent memory only (experiments, checkpoints) |

## Bootstrap (task track)

0. `AGENT_LOAD_RULES.md` + `AGENT_CURRENT.md`
1. `tasks/todo.md` (active phase only)
2. `tasks/plan.md` (snapshot)
3. `CONSTRAINTS.md`
4. Checkpoint from `AGENT_CURRENT.md`
5. `git status` + short `rev`

## Loop body

Build in **`mitsake/`**; vault artifacts under **`ai-vault-scrabble/AI_Vault/`**; one knob per `EX-###`; prereg before JSON.

## TDD (working dir **`mitsake`**)

Use **`.venv\Scripts\python.exe`** under `mitsake` (or repo `mitsake/.venv`). After Rust changes: `.\.venv\Scripts\maturin develop --release`.

| When | Command |
| --- | --- |
| Focused | `.\.venv\Scripts\python.exe -m pytest tests/ -k <expr> -q` |
| Gate | `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |
| Native parity | `$env:SCRABBLE_NATIVE=1; .\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |

Panels: `mitsake/scripts/run_strength_panel.py`, `ex043_macondo_panel.py`.

## Exit

Checkpoint + `AGENT_CURRENT` + `DONE|...` per `scrabble-comms.mdc`.
