---
name: scrabble-gated-dev
description: >-
  Scrabble repo constraint-gated loop and TDD: tasks/plan.md + tasks/todo.md as
  SoT, CONSTRAINTS.md gates, ai-vault-scrabble pytest and EX discipline. Use for
  NWL23 ladder work, strength panels, vault experiments, or when running
  /constraint-gated-development-loop on this project instead of attaching generic
  loop/TDD skills.
---

# Scrabble gated dev (mitsake)

Thin project binding for `constraint-gated-development-loop` + `test-driven-development`. Load this skill instead of the full generic skills when working here.

## Bootstrap (fresh session, task track)

**Authority order** (newer wins):

0. `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` — routing, checkpoint path, next slice (update at session end; do not replace human `CURRENT_STATE` / `NEXT_ACTIONS`)
1. `tasks/todo.md` — `LOOP|...` line + **current phase** tasks only
2. `tasks/plan.md` — overview table, frozen court, dependency graph, **active phase** section
3. `CONSTRAINTS.md` — floor + numbered checks
4. Latest `ai-vault-scrabble/AI_Vault/session_checkpoints/*.md` (by date in filename)
5. `git status` + `git rev-parse --short HEAD` (never reset/clean/stash)

**Do not load by default** when `tasks/todo.md` shows an ACTIVE initiative:

- `AI_Vault/CURRENT_STATE.md` and `NEXT_ACTIONS.md` — historical ENABLE-era narrative; use checkpoint + plan halt line instead
- Full `COMMS_PROTOCOL.md` — `.cursor/rules/scrabble-comms.mdc` is enough until you emit non-trivial packets
- Completed todo phases and `tasks/archive/*`

**On demand** (one file at a time, cite in `STAT`):

| Need | File |
| --- | --- |
| Rung 12 context | `experiments/EX-139-142_nwl23_level5_disposition.md` |
| Equity floor mechanism | `STRENGTH_CROSS_DISCIPLINE_NOTES.md` (equity-floor section) |
| Ladder rung status | `S4_ladder_state.md` |
| Seeds / opponents | `docs/plan/benchmark-seeds.md`, `benchmark-opponents.md` |
| Prereg / results pattern | Neighboring `EX-###_*_preregistration.md` in `AI_Vault/experiments/` |
| Research rules | `ai-vault-scrabble/DEVELOPMENT_IMPROVEMENT_PROTOCOL.md` |

Emit loop state each iteration (from todo header):

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=R-L12-MODEL|open_tasks=<n>|last_slice=<id>|last_gate=<PASS|FAIL|na>
```

## Loop body (same order as generic CGDL)

1. **Plan slice** — next unchecked task in current phase; SDD only for Macondo/API touch in that slice
2. **Build** — `ai-vault-scrabble/`; one knob per `EX-###`; prereg before JSON
3. **Test** — commands below; Prove-It for bugs
4. **Replan** — checkboxes + evidence in todo; do not weaken acceptance criteria
5. **Gate** — `CONSTRAINTS.md` table; loop exit prose per `tasks/loop-exit-report-template.md`

**Strength reporting:** owner text always pairs **mean spread** with **95% CI** when a panel ran.

## TDD commands (discovered stack)

Working directory for engine tests: **`ai-vault-scrabble`**.

| When | Command |
| --- | --- |
| Focused | `python -m pytest tests/ -k <expr> -q` |
| Slice / task gate | `python -m pytest --tb=line --override-ini addopts= -q` |
| Native parity (if slice touches movegen) | `$env:SCRABBLE_NATIVE=1; python -m pytest --tb=line --override-ini addopts= -q` |

Panels / benches: `python scripts/run_strength_panel.py`, `scripts/ex043_macondo_panel.py` — kwargs and seeds only as preregistered; forbidden seeds in `docs/plan/benchmark-seeds.md`.

## Experiment floor (short)

- New behavior → new `EX-###` + prereg md before bench JSON
- No champion default without `CHAMPION_REGISTRY` / adoption bar
- No overwriting bench JSON except documented `--overwrite` rules
- Next indicative seed block: see `tasks/plan.md` and `benchmark-seeds.md` (e.g. `20263051+`)

## Exit

Same as generic CGDL: all todo tasks checked, `CONSTRAINTS.md` checks run with cited output, full pytest once, `CONSTRAINTS.md` not weakened. End with vault checkpoint + `DONE|...` per `scrabble-comms.mdc`.

## When to load generic skills

- `source-driven-development` — unfamiliar Macondo or Python API in the slice
- Full `test-driven-development` — teaching/examples only, not required each session
- Full `constraint-gated-development-loop` — only if this skill is missing
