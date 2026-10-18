# Implementation plan: S4 ladder climb + Track B improvement loop (ARCHIVED)

**Initiative id:** `S4-CLIMB-IMPROVE`  
**Status:** **COMPLETE** (2026-10-18) — active work: [`../plan.md`](../plan.md) — fast ladder through level5-prob; **S4-TOP BLOCKED** on Macondo `leaves.klv2` (**D-S4-SIMMING-DATA**)  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Specs:** [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/spec/strength-toward-sc2.md`](../docs/spec/strength-toward-sc2.md)  
**Capability map:** [`docs/spec/CAPABILITY-MAP-strength-s4.md`](../docs/spec/CAPABILITY-MAP-strength-s4.md)  
**Ladder state:** [`ai-vault-scrabble/AI_Vault/S4_ladder_state.md`](../ai-vault-scrabble/AI_Vault/S4_ladder_state.md)

## Overview

Climb Macondo opponents **one rung at a time** (measure). When a prefix gate says we’re stuck (**crushed** or **significant_loss**), run **one** preregistered internal strength experiment (Track B starts with **EX-050** rust depth-2 vs heuristic). If that passes its own runtime and adoption rules, **re-probe the same ladder rung on new seeds**—no knob-twiddling between games. Track A (CGP oracle) is done; this initiative is **play → lose? → one sophistication → play again**.

## Architecture decisions

| Decision | Rationale |
| --- | --- |
| **Measure vs intervene** | Ladder panels (`ex043` / `s4_macondo_climb`) only **measure**; champion changes only via vault adoption after a named `EX-###`. |
| **Track B first lever** | EX-050 depth-2 is the first improvement hypothesis (mechanism in tree per **D-S3-D2**); new levers need new `EX-###`, not scope creep on EX-050. |
| **Skip rung 3** | `macondo-hasty-plus-eg` stays **SKIP** (**D-S4-HPEG**); climb continues at `macondo-level1-common`. |
| **One opponent per panel EX** | S4 spec; re-test after improvement uses a **new seed block** in `benchmark-seeds.md`. |
| **Engine** | `SCRABBLE_ENGINE=rust`, champion kwargs unless an adoption record changes them. |

## State machine (operational)

```text
RUNG := next uncleared in LADDER_ORDER (skip SKIP + CLEARED)
PROBE: EX-05x prefix (10 games default) vs RUNG opponent
  significant_win → mark CLEARED (optional main) → RUNG := next
  crushed | significant_loss | ambiguous-as-loss → IMPROVE
IMPROVE: preregistered internal EX (Track B: EX-050…)
  SC-RUN ≤ 1200 s projected → prefix vs heuristic → adoption bar if any
  → new PROBE on same RUNG, new seeds
```

## Task list

### Phase 0 — Bootstrap

| Id | Task | Acceptance |
| --- | --- | --- |
| **P-0** | Register **EX-052** seed block `20261951`–`20261960` in `docs/plan/benchmark-seeds.md` | Block documented before prereg cites it |
| **P-1** | Owner go for Track B recorded (**D-S4-B-APPROVE** in `DECISION_LOG.md`) | Plan + todo reference approval |

**Checkpoint P:** `tasks/todo.md` P-0–P-1 checked; pytest floor still green.

### Phase 1 — Ladder measure (first rung: level 1 common)

| Id | Task | Acceptance |
| --- | --- | --- |
| **C-1** | **EX-052** prereg: 10-game prefix vs `macondo-level1-common`, seeds `20261951+`, gates per S4 spec | `AI_Vault/experiments/EX-052_*_preregistration.md` exists before run |
| **C-2** | Run panel: `s4_macondo_climb.py` or `ex043_macondo_panel.py` with `--overwrite` | JSON under `bench-external/`; gate from `classify_prefix_panel` |
| **C-3** | Results md + update `S4_ladder_state.md` | Gate class + mean spread recorded; no champion default change from panel alone |

**Checkpoint C:** If gate **significant_win** → optional EX-052 main (20–40 games, **new** seeds) then advance to **C-4** (next rung). If **stuck** → Phase 2.

### Phase 2 — Track B improvement (EX-050 depth-2)

| Id | Task | Acceptance |
| --- | --- | --- |
| **B-1** | **EX-050** prereg: rust depth-2 treatment vs depth-1 control, heuristic panel, seeds per `benchmark-seeds.md` (new block) | Prereg before any match |
| **B-2** | SC-RUN: 4+4 game timing probe; conservative 40-game estimate **≤ 1200 s** | STOP and replan if fail (do not run main) |
| **B-3** | If B-2 pass: 10-game prefix vs heuristic | Paired Δ + CI in results md |
| **B-4** | Adoption only if `CHAMPION_REGISTRY` / vault bar met | Otherwise **NO_ADOPT**; may still inform whether to retry ladder |
| **B-5** | Re-probe **same** ladder rung (e.g. level1): new `EX-053` prereg + **new seeds** | Does not reuse EX-052 seeds |

**Checkpoint B:** Ladder gate **significant_win** on re-probe → mark rung CLEARED → Phase 1 with next opponent.

### Phase 3 — Repeat rungs (level 2–5, prob, then simming)

| Id | Task | Acceptance |
| --- | --- | --- |
| **C-4** | For each next opponent in `LADDER_ORDER`: repeat C-1–C-3 (new `EX-###` + seed block each time) | Skip `macondo-hasty-plus-eg`; simming only after fast rungs cleared |
| **C-5** | Simming rungs: prereg notes `MACONDO_CGP_BOT_TIMEOUT_SIM`; optional smoke without `--fast-only` | Runtime risk called out before 10-game prefix |

**Checkpoint S4-TOP:** **Significant win** vs hardest **default-level** CGP opponent (spec **S4-TOP**). Elite deferred per spec.

## Verification (every checkpoint)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

Ladder / improvement claims require artifact JSON + results md under `AI_Vault/experiments/`.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| EX-050 hits 1200 s wall again | High | STOP at B-2; new EX with lower cap/candidates/trials |
| Level bots look weak but variance high | Med | Treat ambiguous as loss; optional main only after prefix win |
| Simming prefix wall time | High | Separate prereg; smoke one move before 10-game panel |
| Post-hoc seed picking | High | Register seeds before prereg; forbidden list in `benchmark-seeds.md` |

## Open questions

- Optional **EX-052 main** (20 vs 40 games) after prefix win—default **skip main** until a rung is contested.
- Second improvement lever after EX-050 fails: budget EX vs reply EX—**new prereg**, not decided until EX-050 disposition is recorded.

```text
LOOP|initiative=S4-CLIMB-IMPROVE|constraints=CONSTRAINTS.md|open_tasks=0|s4_top=MITSAKE|cleared=level5-prob
```

---

# Appendix: Track A — CGP bot oracle (COMPLETE)

**Initiative id:** `S4-A-cgp-oracle` · **Completed:** 2026-10-18  
**Evidence:** `AI_Vault/session_checkpoints/2026-10-18-session57-track-a-a8.md`

| Id | Evidence |
| --- | --- |
| A-1–A-8 | `docs/plan/macondo-cgp-bot.md`, helper binary, EX-051, fast smoke, **D-S4-HPEG** |

```text
LOOP|initiative=S4-A-cgp-oracle|open_tasks=0|last_gate=PASS
```
