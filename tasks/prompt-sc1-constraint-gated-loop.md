# Agent prompt: SC-1 close via constraint-gated development loop

Copy everything below the line into a new Agent chat. Attach skill: **constraint-gated-development-loop**. Optionally attach: **planning-and-task-breakdown**, **incremental-implementation**, **test-driven-development**.

---

## Mission

Run **`/constraint-gated-development-loop`** until every applicable task in **`tasks/todo.md`** (initiative **SC1-close**, tasks **SC1-1** … **SC1-10**) is **done** with evidence or the initiative is **HALTED** per prereg gates. Work **exactly one SC1 task per loop iteration** (one slice = one todo), then advance to the next unchecked task.

**Major milestone:** **P1 / SC-1** — Search materially ahead of Heuristic on held-out ENABLE, or documented HALT with artifacts.

**Initiative:** `SC1-close`  
**Exit contract:** repo root **`CONSTRAINTS.md`**  
**Plan:** `tasks/plan.md`  
**Task list:** `tasks/todo.md`  
**Specs:** `docs/spec/scrabble-strength-initiative.md`, `docs/spec/strength-toward-sc2.md`

## Bootstrap (once per session)

1. Read `CONSTRAINTS.md` (do not weaken it).
2. Read `tasks/plan.md`, `tasks/todo.md`, both specs above.
3. Read `ai-vault-scrabble/AI_Vault/COMMS_PROTOCOL.md`, `CHAMPION_REGISTRY.md`, `EX-044_simulation_budget_results.md`, `R1_RUST_INTEGRATION_RECORD.md`, latest relevant `session_checkpoints/*.md`.
4. Run `git status` and `git rev-parse HEAD`; **no reset, clean, stash, or discard** of uncommitted work.
5. Emit:  
   `LOOP|initiative=SC1-close|constraints=CONSTRAINTS.md|open_tasks=<n>|last_gate=na`
6. Complete **SC1-1** (read-only) as first iteration if not already checked.

**Defaults (override only if owner says so in-thread):**

- Strength lane: **EX-045** bounded depth-2 vs depth-1 control (not EX-044 rerun).
- Engine: **`SCRABBLE_ENGINE=rust`** on all long runs; record in JSON.
- Seeds: block from **`20261761`** (set in SC1-2 prereg).
- OSS (**EX-046**): **no** until SC-INT continue; **SC1-9** optional.
- Do **not** commit unless user asks.

## Loop body (one SC1 task per iteration)

| Step | Skill | Action |
| --- | --- | --- |
| ① | planning-and-task-breakdown ⇄ source-driven-development | Next **unchecked** SC1-* task only; acceptance criteria + files |
| ② | incremental-implementation | Smallest slice for **that task**; ≤ ~5 files unless replan says otherwise |
| ③ | test-driven-development | RED→GREEN for new code; full pytest at checkpoint rows |
| ④ | planning-and-task-breakdown | Check off criteria with **command + result**; note skip/HALT jumps (SC1-4/5/6) |
| ⑤ | constraint gate | `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q` |

After each iteration:

- `LOOP|iteration=<n>|gate=PASS|open_tasks=<n>|last_slice=SC1-x`
- or `LOOP|iteration=<n>|gate=FAIL|check=<name>|open_tasks=<n>`

## Task chain (strict order; skip via gates only)

```text
SC1-1 → SC1-2 → SC1-3 → SC1-4 → SC1-5 → [Checkpoint] → SC1-6 → SC1-7 → SC1-8 → SC1-9? → SC1-10
                │         │         │
                └─ PROFILE STOP ────┴─ RUNTIME STOP ────┴─ PREFIX REJECT ──→ SC1-10 (skip middle)
```

| Task | Done when | HALT / skip |
| --- | --- | --- |
| **SC1-1** | Loop state + reads | — |
| **SC1-2** | EX-045 prereg + seeds + registry | — |
| **SC1-3** | Runner + unit tests, no long runs | — |
| **SC1-4** | Profile artifact; ratio ≤ 2.05 | **STOP** → SC1-10 |
| **SC1-5** | Probe JSON; SC-RUN ≤ 1200 s conservative | **STOP** → SC1-10 |
| **SC1-6** | Prefix 10 JSON; SC-INT kill applied | **REJECT** → SC1-8/10 |
| **SC1-7** | Main 40 only if continue ≥ +5 prefix Δ | Skip if prereg says no |
| **SC1-8** | `DECISION_LOG` + registry if adopt | — |
| **SC1-9** | EX-046 go/no or run | Skip if OSS gate closed |
| **SC1-10** | Checkpoint + loop exit report | Always at end |

## Vault discipline

- One intervention per **EX-045**; new behavior needs new **EX-###** if hypothesis changes.
- Forbidden seeds: `docs/plan/benchmark-seeds.md`, `scrabble_engine/benchmark_seeds.py`.
- No strength claims without JSON + results md under `AI_Vault/experiments/`.
- Session with code/decisions: `session_checkpoints/` + **`DONE`** packet.

## Forbidden

- Rerun **EX-044** config; **EX-036** `max_equity`; retune **HY-001**.
- Champion default promotion without SC-1 bar + vault adoption.
- Import Macondo/Quackle source; external binary only per EX-043.
- Raise **1200 s** SC-RUN ceiling in `CONSTRAINTS.md` after seeing timings.

## Exit (initiative DONE or HALTED)

1. All non-skipped **SC1-*** tasks checked with evidence.
2. **CONSTRAINTS.md** checks pass on final diff.
3. Full pytest once after last code slice.
4. **SC1-10** includes **Plain language summary** and **What you should do next** (`tasks/loop-exit-report-template.md`).

`LOOP|status=HALTED|reason=<profile|runtime|prefix_reject|...>|open_tasks=<list>`

## Success criteria reminder

| ID | Meaning |
| --- | --- |
| **SC1-PROFILE** | Depth-2 rust profile ratio ≤ 2.05 |
| **SC-RUN** | Conservative 40-game projection ≤ 1200 s |
| **SC-INT** | Prefix paired Δspread > 0 (new seeds) |
| **SC-1** | Main: CI lower > 0, mean Δ ≥ +8 vs control (if main run) |

## Commands (reference)

```text
cd ai-vault-scrabble
python -m pytest --tb=line --override-ini addopts= -q

# After SC1-3
python scripts/ex045_depth2_rust.py --help

# Long stages: exact flags per EX-045 prereg (rust env)
set SCRABBLE_ENGINE=rust
```

---

**Start now:** Bootstrap, complete **SC1-1**, then **SC1-2**, and continue **one todo per iteration** until **SC1-10** or a preregistered **STOP** jumps to **SC1-10**.
