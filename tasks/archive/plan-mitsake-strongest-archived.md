# Implementation plan: Mitsake strongest engine (Macondo ladder + depth compare)

**Initiative id:** `MITSAKE-STRONGEST`  
**Status:** **ARCHIVED / SUPERSEDED** — active work: [`../plan.md`](../plan.md) (`NWL23-MACONDO-ELITE`)  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Intent:** [`docs/intent/scrabble-ai.md`](../docs/intent/scrabble-ai.md)  
**Specs:** [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md)  
**Task list:** [`todo-mitsake-strongest-archived.md`](todo-mitsake-strongest-archived.md)  
**Prior work:** S4 fast ladder **COMPLETE** through `level5-prob` (depth-2 ladder kwargs on L5 only); simming **BLOCKED** (**D-S4-SIMMING-DATA**). P2 heuristic lane **COMPLETE** (**D-P2-EX071** NO_ADOPT trials=8).

## Overview

Climb the **remaining Macondo ladder** (simming → fast-ml → elite) with **paired depth-1 vs depth-2** panels on **identical seeds** per rung. Choose the search depth that wins **engine-vs-engine**, not the heuristic panel. If depth-1 is **≥ depth-2** on a preregistered compare, **break out** of the depth-2 track and finish the ladder on **depth-1 champion kwargs**. If depth-2 **≫ depth-1**, **continue the full plan** using **ladder depth-2 kwargs** (EX-069 family: `rollout_depth=2`, `rollout_depth_ms_cap=1200`, trials=4, candidates=6) until a rung fails or elite is cleared.

**Heuristic:** Run a **light sanity** prefix (optional, same EX) when promoting defaults — document only; does not block ladder advance.

## Architecture decisions

| Decision | Rationale |
| --- | --- |
| **Engine supremacy court** | Promotion of **default search depth** for “mitsake vs engines” follows **paired Macondo Δspread (d2 − d1)**, not P0 heuristic SC-1 alone. |
| **One opponent per EX** | S4 discipline; depth compare is a **second arm** in the same EX, not a mixed intervention. |
| **Depth-2 kwargs frozen per initiative** | Unless a **new** `EX-###` changes one knob (cap, candidates); EX-069 settings are the treatment default for compare. |
| **Unblock before simming** | No simming/fast-ml/elite strength claims without `leaves.klv2` for ENABLE1. |
| **Champion registry** | Default code kwargs change only via `DECISION_LOG` after compare + ladder gates; ladder-only wins stay documented as **D-*** ladder-only until owner adopts. |

## Depth compare state machine

Preregister thresholds per rung (defaults align with S4 **significant win** language):

| Gate | Rule (paired Δ = spread_d2 − spread_d1, same seeds) | Action |
| --- | --- | --- |
| **BREAKOUT (1 ≥ 2)** | `mean_delta_spread ≤ 0` **or** (95% CI upper ≤ 0) **or** depth-1 alone already **significant_win** vs opponent and `mean_delta_spread < +5` | Set `ladder_search_depth := 1` for **all subsequent rungs**; skip depth-2 arms on later rungs; continue ladder with champion depth-1. Record **D-MITSAKE-D1**. |
| **CONTINUE (2 ≫ 1)** | `mean_delta_spread ≥ +5` **and** 95% CI lower **> 0** on prefix (10 games) | Set `ladder_search_depth := 2` (EX-069 kwargs); continue plan through harder rungs using depth-2 until BREAKOUT or initiative complete. Record **D-MITSAKE-D2** segment. |
| **Ambiguous compare** | CI crosses 0, not CONTINUE | **Do not advance** rung; optional 20–40 game main on **new seeds** or one improvement EX (EX-072 knob); do not change depth policy on noise. |

```text
UNBLOCK (leaves.klv2)
    └── HARNESS (paired d1 vs d2 Macondo runner)
            └── RUNG := first uncleared simming+ (macondo-simming … elite)
                    DEPTH_PROBE: paired prefix 10 games, new seeds
                      BREAKOUT → ladder_depth=1 → CLIMB(rungs, depth=1)
                      CONTINUE → ladder_depth=2 → CLIMB(rungs, depth=2)
                      ambiguous → IMPROVE or MAIN; retry RUNG
                    CLIMB: significant_win vs O → next O
                    all default rungs → ELITE (same machine)
```

## Rung order (from `LADDER_ORDER`)

**Start here (blocked / next):**

1. `macondo-simming` (EX-061 seeds reserved `20262041+` — use **new** block `20262191+` for MITSAKE-STRONGEST)
2. `macondo-simming-no-eg`
3. `macondo-simming-infer`
4. `macondo-simming-infer-no-eg`
5. `macondo-fast-ml`
6. `macondo-elite` (after S4-TOP default rungs)

**Already cleared (depth-1 measure):** HASTY through level5-prob (see `S4_ladder_state.md`). **Optional M-0:** Re-run **level5-prob** paired depth compare on `20262191+` to seed `ladder_search_depth` before simming.

## Seed registry (register in Phase M-1)

| Block | `base_seed` | Use |
| --- | --- | --- |
| Depth compare + simming ladder | `20262191` | 10-game prefixes per EX (`20262191`…); reserve +10 per EX |
| Next block | `20262201` | Overflow after ~10 EX prefixes |

## Verification (every checkpoint)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

Strength: JSON under `AI_Vault/experiments/bench-external/` + `EX-###_*_results.md`.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Simming wall time | High | SC-RUN per opponent; `MACONDO_CGP_BOT_TIMEOUT_SIM`; prefix before main |
| Depth-2 hurts on simming | Med | BREAKOUT to depth-1 automatically |
| Heuristic regression | Med | Optional 4-game heuristic sanity when adopting depth-2 default |
| leaves.klv2 wrong lexicon | High | ENABLE1 path documented in Macondo install; smoke EX-061 |

## Open questions

- **Owner:** Adopt depth-2 as **global default** if CONTINUE through simming but BREAKOUT on elite — per-rung depth policy vs single default.
- **Main panel size:** 10 vs 40 games on simming rungs — prereg per EX from SC-RUN.

```text
LOOP|initiative=MITSAKE-STRONGEST|constraints=CONSTRAINTS.md|phase=M-0|open_tasks=see todo-mitsake-strongest.md
```
