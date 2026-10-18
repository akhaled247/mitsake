# Implementation plan: NWL23 full migration + Macondo ladder through elite

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Status:** **ACTIVE** (2026-10-18 session 68) — rung 1 **`macondo-hasty-cgp` CLEARED** (**EX-122**, equity-static court kwargs); climbing rung 2+  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Intent:** [`docs/intent/scrabble-ai.md`](../docs/intent/scrabble-ai.md) (#1 goal: Stockfish of Scrabble)  
**Task list:** [`tasks/todo.md`](todo.md)  
**Prior initiatives (archived):** [`tasks/archive/initiatives-completed.md`](archive/initiatives-completed.md)  
**Specs:** [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md), [`docs/plan/benchmark-seeds.md`](../docs/plan/benchmark-seeds.md)

## Overview

**Full product switch** to **NWL23** (CSW24 deferred). Rebuild evaluation alignment with Macondo, upgrade Macondo + CGP tooling to the **latest stable** stack that passes full-bot smoke, then **re-climb the entire default Macondo ladder** on NWL23 with **no ENABLE-specific fallbacks** (full `SIMMING_BOT` including endgame). **Exit:** preregistered **significant_win** vs **`macondo-elite`** on a held-out prefix (10 games default; main if ambiguous per S4).

**Promotion court:** Macondo ladder / engine panels primary; heuristic panels **guardrail only** (new NWL23 P0 remeasure).

**Depth policy (unchanged package):** depth-1 @ **2500 ms** vs depth-2 @ **1200 ms** for ladder kwargs (`ex_macondo_depth_compare.py`); matched-cap study optional later.

**Simming strategy:** 1-game probe + SC-RUN timing; if **fast-ml / elite** are faster than simming, **tentatively** climb those rungs first, then return to simming rungs.

**Runtime:** Fast rungs keep **≤1200 s** projected for 40-game mains; simming/elite ceilings set from **SC-RUN** per opponent (prereg per `EX-###`).

ENABLE ladder wins **do not transfer** to NWL23.

## Architecture decisions

| Decision | Rationale |
| --- | --- |
| **NWL23 canonical** | Tournament English + Macondo-native leaves/GADDAG/simming |
| **Reproducibility** | Pinned Macondo release + `vendor_macondo_nwl23_data.py` (kwg/klv2); lexicon in every JSON |
| **Macondo upgrade** | Latest **stable** release + rebuilt `macondo-cgp-bot` |
| **Equity alignment** | SearchAgent uses **NWL23 leave data**, not ENABLE placeholders |
| **Bot policy audit** | Vault note: Macondo bot classes vs our reply/rollout assumptions |
| **No ENABLE fallbacks on NWL** | Full simming bots only on NWL23 CGP path |
| **Ladder order flex** | Timing probe may run fast-ml/elite before simming |
| **CSW24** | After elite exit on NWL23 |

## Dependency graph

```text
Macondo upgrade + NWL23 data vendor → full CGP smoke
Lexicon default + CGP NWL23 + tests/docs
Bot audit → NWL23 equity in SearchAgent
NWL23 P0 guardrail + seeds
Depth compare (EX-091) → re-climb fast ladder → timing/simming probe
→ fast-ml/elite or simming per gate → elite significant_win (EXIT)
```

## Ladder & experiment map (indicative)

Register seeds before prereg (start **`20262231`**). See [`todo.md`](todo.md) for task IDs **N-0…N-25**.

| Phase | EX (indicative) | Purpose |
| --- | --- | --- |
| Guardrail | EX-090 | P0 search vs heuristic, NWL23 |
| Depth | EX-091 | Paired d1/d2 vs level5-prob |
| Fast ladder | EX-092–EX-096 | HASTY → level5 |
| Timing / probe | EX-106–EX-107 | SC-RUN; 1-game simming |
| Reorder | EX-108–EX-109 | fast-ml, elite if faster |
| Simming | EX-110–EX-114 | simming family |
| EXIT | EX-109 or EX-115 | elite significant_win |

## Verification

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Macondo upgrade breaks CGP helper | High | Pin version; full smoke; rollback |
| Equity import wrong | High | Audit + unit tests |
| Simming wall time | High | SC-RUN; defer simming per gate |

```text
LOOP|initiative=NWL23-MACONDO-ELITE|constraints=CONSTRAINTS.md|exit=elite_significant_win|lexicon=NWL23
```

---

## Phase N-Rung2 — `macondo-no-leave` (active)

**Goal:** Formal **significant_win** vs rung 2 on NWL23 with **ladder court kwargs** (same package that cleared rung 1 in EX-122). Advance `S4_ladder_state` to rung 3 (skip `macondo-hasty-plus-eg` per **D-S4-HPEG**).

**Context:** EX-093 (+66.2, significant_win) used **pre–rung-1** champion kwargs and is **not** a substitute for ordered re-climb after EX-122. Court config is documented in `S4_ladder_state.md` and `agents.NWL23_EQUITY_STATIC_LEAD_FLOOR`.

### Court kwargs (frozen for EX-125 unless prereg amends)

| Parameter | Value |
| --- | --- |
| Opponent | `macondo-no-leave` (`NO_LEAVE_BOT`, CGP `BestPlay`) |
| `search_equity_lead_floor` | `1e9` (`NWL23_EQUITY_STATIC_LEAD_FLOOR`) |
| `search_candidates` / `search_trials` | 6 / 4 (champion) |
| `search_rollout_depth` | 1 |
| `search_reply_eval` / `search_rollout_utility` | `max_score` / `legacy` |
| Lexicon | default NWL23 |
| Seeds | **EX-125:** `20262771`–`20262780` (10-game prefix); confirm/main on **new** blocks if ambiguous |

### Gate (S4 defaults)

- **Advance:** mean spread ≥ +8 and paired 95% CI lower **> 0** (`classify_prefix_panel` → `significant_win`).
- **Stuck:** `significant_loss` or `crushed` → improvement loop (new single-knob `EX-###`); do not change court kwargs after seeing results.
- **Ambiguous prefix:** optional confirm (10g, new seeds) or main (20g, new seeds) per prereg **before** run.

### Command sketch

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'   # or python; record backend in artifact
.\.venv\Scripts\python.exe scripts/s4_macondo_climb.py ^
  --base-seed 20262771 --games 10 --experiment-id EX-125 ^
  --macondo-opponent macondo-no-leave ^
  --search-equity-lead-floor 1000000000 ^
  --json-out AI_Vault/experiments/bench-external/EX-125_nwl23_no_leave_20262771_10games.json ^
  --overwrite
```

### Dependency graph (this phase)

```text
N-28 prereg + seeds → N-29 panel run → N-30 vault results
                              │
                              ├─ significant_win → N-31 ladder state → N-32 checkpoint → rung 3 plan
                              ├─ ambiguous → N-30b confirm/main (preregistered)
                              └─ loss/crushed → halt rung 2; new improvement EX (out of scope until triggered)
```

### Risks

| Risk | Mitigation |
| --- | --- |
| NO_LEAVE policy differs from HASTY; equity-static may be insufficient | Preregister one fallback knob only if prefix fails (e.g. dual pool or `max_equity` reply)—not in EX-125 |
| EX-093 optimism | Treat as prior only; fresh seeds + court kwargs |
| Rust/Python drift | `pytest` + `maturin develop --release` after native edits |

```text
LOOP|phase=N-Rung2|opponent=macondo-no-leave|ex=EX-125|seeds=20262771
```
