# Statement of intent — Scrabble AI (confirmed 2026-10-16)

Source: `/interview-me` session. Explicit **yes** from project owner.

## Outcome

Build **mitsake** as the **strongest Scrabble engine** in the open-source ecosystem — the **Stockfish of Scrabble**: beat **every serious engine opponent** on a fair, reproducible harness (Macondo ladder through simming/elite first), then use that strength as the base for a **~6-month path toward elite human play**. The heuristic agent remains a **regression sanity check**, not the definition of “best engine.”

## User

**Project owner** — strength that can be **benchmarked** (including vs other engines), not a mass-market product.

## Why now

The research loop has produced **signal without adoption** (`SearchAgent` still behind `HeuristicAgent` on ENABLE). The priority is **top-human trajectory**, so **timeline beats perfect process** when gains are real.

## Success

- **Adoption bar (ideal):** Preregistered match where treatment beats control with **95% CI lower bound > 0** and **~+8 mean spread** (existing vault win bar) before promoting champion defaults.
- **Speed path:** When **significant strength improvements** are visible, **speed > rigor** — faster iteration, looser gates, or default changes **without** waiting for a full inconclusive streak — but not “tune after every peek.”
- **Milestones:** **Dominance on the Macondo difficulty ladder** (default rungs through simming, then elite); **meaningful progress toward elite humans within six months** (not deferred to “someday”).

## Constraint

**Speed > rigor** only when tied to **significant result improvements**; discipline remains useful for major champion promotions, not as a straitjacket under deadline pressure.

## Out of scope (six months)

| Item | Notes |
| --- | --- |
| Full WESPA tournament director | No clock/challenge/resign product |
| Mobile | — |
| SaaS | — |
| Importing Quackle/Macondo wholesale | **Allowed** as **opponents / test harnesses only** |
| Polished public launch | Keep **local** play/analyze UI honest and usable |

## Related docs

- Spec: [`../spec/scrabble-strength-initiative.md`](../spec/scrabble-strength-initiative.md)
- Plan: [`../plan/six-month-strength-roadmap.md`](../plan/six-month-strength-roadmap.md)
- **Active engine-supremacy plan:** [`../../tasks/plan.md`](../../tasks/plan.md) (`NWL23-MACONDO-ELITE`)
