# Implementation plan: Engine strength (champion promotion path)

**Initiative id:** `P2-ENGINE-STRENGTH`  
**Status:** **E-0–E-8 complete** (2026-10-18) — Lane 1 **NO_ADOPT**; Lane 2 (EX-072) deferred  
**ARCHIVED** — north star now [`../plan.md`](../plan.md) (`NWL23-MACONDO-ELITE`)  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Specs:** [`docs/spec/strength-toward-sc2.md`](../docs/spec/strength-toward-sc2.md), [`ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md`](../ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md)  
**Task list:** [`todo-engine-strength-archived.md`](todo-engine-strength-archived.md)  
**Related:** S4 — [`plan-s4-climb-improve-archived.md`](plan-s4-climb-improve-archived.md)

## Overview

Increase **default-eligible** playing strength by beating the **held-out P0 panel** (`search` vs `heuristic`, `base_seed=20261601`, 40 games, rust champion kwargs). Macondo ladder wins are **secondary validation** after a candidate passes internal adoption gates. Work proceeds as **one intervention per `EX-###`**, with SC-RUN before any 40-game main.

**North star metric:** SC-1 in `CONSTRAINTS.md` — mean spread above champion baseline on P0; paired Δ vs incumbent with **95% CI lower > 0** when comparing arms in the same EX.

## Architecture decisions

| Decision | Rationale |
| --- | --- |
| **P0 is the promotion court** | EX-041 guard (+4.0 mean on P0); Macondo +700 spreads on weak bots do not justify default changes. |
| **One lever per EX** | Vault discipline; no post-hoc threshold edits. |
| **SC-RUN before main** | 4+4 (or preregistered probe) + conservative 40-game wall ≤ **1200 s** (EX-027 CV rule). |
| **Closed lanes** | Do not reopen: `reply_eval=max_equity` (D-036), rollout utility swap (D-016), flip (D-025), score filter (D-035), `pair_trial_samples` / `isolated_trial_sampling` as defaults (D-017–D-018). |
| **Depth-2 is candidate, not champion** | Rust mechanism landed (**D-S3-D2**); EX-050 heuristic prefix **+0.40** Δ → **NO_ADOPT** (**D-S4-EX050**). Ladder-only depth-2 ≠ promotion. |
| **Engine** | `SCRABBLE_ENGINE=rust` for all strength panels unless prereg documents python arm. |

## Dependency graph

```text
E-0 pytest floor
    └── E-1 P0 baseline remeasure (artifact)
            └── E-2 pick Lane (prereg EX-07x)
                    ├── E-3 profile / mechanism (optional, cheap)
                    ├── E-4 SC-RUN probe
                    ├── E-5 prefix 10 vs heuristic (if E-4 pass)
                    └── E-6 main 40 vs heuristic (if E-5 pass)
                            └── E-7 adoption / NO_ADOPT → CHAMPION_REGISTRY
Optional parallel (no default change):
    E-8 Macondo stress (level5-prob or simming after leaves vendored)
```

## Improvement lanes (priority order)

| Priority | Lane | Hypothesis | Cheap falsification | Notes |
| --- | --- | --- | --- | --- |
| **1** | **Simulation budget @ depth-1** | trials **4→8** (or candidates 6→8) reduces rollout variance; improves P0 spread without depth-2 cost | 4-game wall probe + P0 prefix | EX-068 improved Macondo mean but not CI; worth paired **vs control** on **new seeds** |
| **2** | **Depth-2 with less fallback** | More trials complete at depth-2 under cap (higher cap, fewer candidates, or adaptive cap) → positive paired Δ vs depth-1 | 3-fixture profile wall ratio ≤ 2.05; SC-RUN pass | EX-050 SC-RUN pass; prefix flat — tune **one** knob per EX |
| **3** | **Gated depth-2** | Apply depth-2 only when bag/turn features predict high reply sensitivity (OR: midgame+) | Unit tests + small prefix | New design doc; higher implementation risk |
| **4** | **Leave / exposure / rack inference** | Better terminal / leave model (HY-001, HY-003) | Fixture where posterior rack changes move | Blocked on data or speed; **after** lanes 1–2 fail |

**Not next:** reply model retune (NEXT_ACTIONS), Macondo easy rungs, default depth-2 from ladder-only EX-069.

## Seed registry (register before prereg)

| EX (proposed) | Purpose | `base_seed` block (10 prefix / 4 probe) |
| --- | --- | --- |
| EX-070 | P0 remeasure (rust champion) | `20261601` (existing P0; **no** new adoption claim if only confirmatory) |
| EX-071 | trials=8 vs 4, depth-1 | `20262131` … `20262140` (probe: `20262131`–`20262134`) |
| EX-072 | depth-2 cap/candidates variant | `20262141` … `20262150` |
| EX-073 | gated depth-2 (if E-3 design approved) | `20262151` … `20262160` |

Add rows to `docs/plan/benchmark-seeds.md` in **E-2** before citing in prereg.

## Verification (every checkpoint)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

Strength claims: JSON + `AI_Vault/experiments/EX-###_*_results.md`.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| P0 already near ceiling vs heuristic | Med | Prefix on **new** seeds; paired design; mechanism audit on losses |
| SC-RUN fail | High | STOP; new EX id with cheaper arm |
| Depth-2 helps Macondo but not heuristic | Med | Do not promote; document **D-*** split |
| Conflicting with S4-TOP ops work | Low | Keep Macondo data vendoring in S4 todo; engine plan does not require it for P0 |

## Open questions

- **EX-070:** Confirmatory P0 only vs formal re-baseline after rust — owner can waive if EX-041 artifact trusted.
- **Win bar:** Use EX-022 family (+8 mean, CI lower > 0) for prefix continue-to-main, or P0 SC-1 only for adoption — **lock in prereg**.

```text
LOOP|initiative=P2-ENGINE-STRENGTH|constraints=CONSTRAINTS.md|phase=complete|open_tasks=0|last_gate=PASS|decision=D-P2-EX071
```
