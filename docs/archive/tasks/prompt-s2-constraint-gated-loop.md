# Agent prompt: S2 todos via constraint-gated development loop

**Superseded for next work (post EX-044 HALT + R1-P DONE):** use [`prompt-sc1-constraint-gated-loop.md`](prompt-sc1-constraint-gated-loop.md) and `tasks/todo.md` initiative **SC1-close**. Keep this file as historical reference for the EX-044 loop that already ran.

Copy everything below the line into a new Agent chat. Attach skill: **constraint-gated-development-loop**. Optionally attach: **planning-and-task-breakdown**, **test-driven-development**, **incremental-implementation**, **git-workflow-and-versioning**.

---

## Mission

Run **`/constraint-gated-development-loop`** until every applicable task in **`tasks/todo.md`** section **S2 — Strength toward SC-2** is **done** (checked off with evidence) or **explicitly HALTED** with documented blockers. Do not stop after one slice if more S2 tasks remain and gates pass.

**Initiative:** `S2-strength`  
**Exit contract:** repo root **`CONSTRAINTS.md`**  
**Plan:** `tasks/plan.md` (section S2)  
**Task list:** `tasks/todo.md` (S2-1 … S2-9)  
**Spec:** `docs/spec/strength-toward-sc2.md`

## Bootstrap (once per session)

1. Read `CONSTRAINTS.md` (do not weaken it to pass a gate).
2. Read `tasks/plan.md`, `tasks/todo.md`, `docs/spec/strength-toward-sc2.md`.
3. Read `ai-vault-scrabble/AI_Vault/COMMS_PROTOCOL.md`, `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, latest `session_checkpoints/*.md`.
4. Read `ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md` (champion-guarded-legacy-depth1).
5. Run `git status` and note `git rev-parse HEAD`; **no reset, clean, stash, or discard** of uncommitted work.
6. Emit:  
   `LOOP|initiative=S2-strength|constraints=CONSTRAINTS.md|open_tasks=<n>|last_gate=na`

If **S2-1** is not approved yet: apply spec defaults **only if owner message in-thread approves the spec**; otherwise complete S2-1 (record approval in `DECISION_LOG` or checkpoint) before any EX-044 code or long runs.

**Spec open questions — use these defaults unless the user overrides in-thread:**

- OSS-only bet (OSS prefix without champion promotion): **no** — require SC-INT prefix continue or adoption before EX-046.
- EX-045 parallel with EX-044: **no** — lane 2 only after EX-044 REJECT or runtime STOP (skip S2-8 unless owner says parallel).

## Loop body (repeat per task / sub-task)

Work **one slice** per iteration. Order is strict **① → ⑤**:

| Step | Skill | Action |
| --- | --- | --- |
| ① | planning-and-task-breakdown ⇄ source-driven-development (tandem) | Pick next **unchecked** S2 task; acceptance criteria + files; doc-fetch only for APIs touched this slice |
| ② | incremental-implementation | Smallest vertical slice; ≤ ~5 files unless replan documents expansion |
| ③ | test-driven-development | RED→GREEN for new behavior; focused pytest during slice |
| ④ | planning-and-task-breakdown | Mark criteria with **command + result**; update `tasks/todo.md` checkboxes; replan gaps |
| ⑤ | constraint gate | `cd ai-vault-scrabble` → `python -m pytest --tb=line --override-ini addopts= -q` (exit 0); floor rules on diff |

Emit after each iteration:

- `LOOP|iteration=<n>|gate=PASS|open_tasks=<n>|last_slice=<S2-x>`
- or `LOOP|iteration=<n>|gate=FAIL|check=<name>|open_tasks=<n>`

## Task map (execute in dependency order)

| Task | What “done” means | Skip / HALT when |
| --- | --- | --- |
| **S2-1** | Spec approved; open questions resolved or defaulted in spec + vault note | — |
| **S2-2** | `EX-044_simulation_budget_preregistration.md`, seeds in `benchmark-seeds.md`, `EXPERIMENT_REGISTRY` row | Blocked on S2-1 |
| **S2-3** | Runtime probe JSON; SC-RUN ≤ 1200 s projected for 40-game **or** `STOP_AT_RUNTIME_GATE` in results md | Blocked on S2-2; if STOP, skip S2-4/S2-5, document HALT reason |
| **S2-4** | Prefix 10 vs heuristic JSON + `EX-044_simulation_budget_results.md`; kill rule applied | Blocked on S2-3 pass |
| **Checkpoint** | Full pytest; prefix REJECT/CONTINUE; **ASK** user before S2-5 or S2-7 if spec requires human review | — |
| **S2-5** | 40-game panel **only if** prereg continue rule met | Skip if S2-4 REJECT |
| **S2-6** | `DECISION_LOG` or checkpoint: go/no on EX-046 | If no → `LOOP|status=HALTED|reason=oss_gate_declined` (S2-7 skipped) |
| **S2-7** | EX-046 prereg + seeds + `bench-external/EX-046_*_10games.json` + results md; SC-2 only if mean spread > 0 | Blocked on S2-6 go; Macondo at `.tools/macondo-v0.13.8`, EX-043 protocol |
| **S2-8** | EX-045 lane 2 | **Skip** unless owner enabled parallel or EX-044 REJECT |
| **S2-9** | Quackle lexicon/install spike in `benchmark-opponents.md` | Optional; no strength claim |

After **S2-7** or justified HALT, update P2 section in `tasks/todo.md` (P2-4) with evidence links.

## Vault discipline

- **One intervention per `EX-###`** (EX-044 = simulation budget only; EX-046 = OSS retry only).
- Forbidden seeds: `docs/plan/benchmark-seeds.md` + `scrabble_engine/benchmark_seeds.py`.
- No champion **default** changes without `CHAMPION_REGISTRY` + `DECISION_LOG` adoption bar.
- No strength claims without JSON + results md under `ai-vault-scrabble/AI_Vault/experiments/`.
- Session that changes code/decisions: new `session_checkpoints/YYYY-MM-DD-sessionNN-*.md` + **`DONE`** packet per `COMMS_PROTOCOL.md`.

## Forbidden (do not)

- Rerun **EX-036** `max_equity` or retune **HY-001**.
- Depth-2 **40-game** without new prereg + runtime gate.
- Treat P0/P1 guard heuristic panel as OSS win.
- Import Quackle/Macondo source; external process only for OSS.
- Re-litigate EX-043 CGP harness except bugs blocking EX-046.
- Commit unless user asks.

## Exit conditions (all required to declare initiative DONE)

1. Every **non-skipped** S2 task in `tasks/todo.md` checked with cited evidence.
2. All **CONSTRAINTS.md** enforced checks pass on final diff.
3. Full pytest once after last slice.
4. `CONSTRAINTS.md` unchanged to hide failures.

If blocked (runtime gate, prefix kill, OSS declined, missing Macondo binary):  
`LOOP|status=HALTED|reason=<short>|open_tasks=<list>` and list failing checks + artifact paths.

## Loop exit report (required — owner-facing)

When the loop **ends** (DONE or HALTED), the final message to the owner must include **after** technical `LOOP` / `DONE` packets:

1. **Plain language summary** — see `tasks/loop-exit-report-template.md` § Required structure.
2. **What you should do next** — 3–5 numbered, concrete actions (owner choices vs agent follow-up).

Tone and depth: match the canonical example in that file (EX-044 S2 halt). Do not skip this block to save tokens.

## Success criteria reminder

- **SC-INT:** EX-044 prefix vs heuristic on **new** seeds (prereg rules).
- **SC-2:** EX-046 prefix mean spread **> 0** vs pinned Macondo HASTY, fair CGP, `bench-external/` artifacts.
- **SC-RUN:** 40-game wall projection ≤ 1200 s or documented STOP.

## Commands (reference)

```text
cd ai-vault-scrabble
python -m pytest --tb=line --override-ini addopts= -q

# After S2-2+ per prereg / scripts/ex044_simulation_budget.py
python scripts/run_strength_panel.py --help

# S2-7 only
python scripts/ex043_macondo_panel.py --base-seed <SEED> --games 10 \
  --json-out AI_Vault/experiments/bench-external/EX-046_macondo_prefix_<SEED>_10games.json --overwrite
```

---

**Start now:** Bootstrap, count open S2 tasks, begin at the first unchecked task (likely S2-1 or S2-2 if spec already approved in this thread), and continue the loop until exit or HALT.
