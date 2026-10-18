# Implementation plan: NWL23 full migration + Macondo ladder through elite

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Status:** **INFRA COMPLETE** (2026-10-18) — ladder strength court → [`tasks/archive/todo-nwl23-ladder-open.md`](archive/todo-nwl23-ladder-open.md)  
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
