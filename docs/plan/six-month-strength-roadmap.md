# Six-month strength roadmap

**Window:** 2026-10-16 → 2027-04-16 (approx.)  
**Intent:** [`intent/scrabble-ai.md`](../intent/scrabble-ai.md)  
**Spec:** [`spec/scrabble-strength-initiative.md`](../spec/scrabble-strength-initiative.md)

**North star (2026-10-18):** **Strongest open-source Scrabble engine** (Macondo ladder through simming/elite). Active plan: [`tasks/plan.md`](../../tasks/plan.md) (`NWL23-MACONDO-ELITE`).

**Starting point (vault):** Champion `champion-guarded-legacy-depth1`, rust backend; **+4.0** vs heuristic on P0 (EX-041/070); fast Macondo ladder cleared; simming **blocked** on `leaves.klv2`.

---

## Phase overview

```text
P0 Bench ──► P2 OSS / Macondo supremacy ──► P3 Lexicon fairness ──► P4 Human track
     │              │ (MITSAKE-STRONGEST)          │                    │
  weeks 1-2      weeks 4-16                 weeks 10-18          weeks 12-26
```

P1 (beat heuristic) remains a **guardrail**, not the primary milestone — see intent doc.

Phases overlap intentionally (speed > rigor when gains are significant).

---

## P0 — Benchmark harness (weeks 1–2)

**Goal:** One command produces comparable JSON for internal and external opponents.

| Task | Acceptance criteria |
| --- | --- |
| P0.1 Seed registry | Document **held-out** seed list — [`benchmark-seeds.md`](benchmark-seeds.md) |
| P0.2 Panel runner | Script or documented `match_eval` invocations for search vs heuristic, fixed candidates/trials, wall-time logged |
| P0.3 OSS hook | Document how to run **Macondo/Quackle** (or other) on **same seed/protocol** without importing code; store results under `AI_Vault/experiments/bench-external/` |
| P0.4 Baseline snapshot | One JSON artifact: current champion vs heuristic, 40 games, fresh seed block |

**Exit:** Re-run baseline in &lt; 30 min owner time; artifacts committed or vault-referenced.

---

## P1 — Close the heuristic gap (weeks 2–8) — **critical**

**Goal:** SC-1 — Search **ahead of** Heuristic on held-out ENABLE with adoption-grade evidence (or fast-path sign-off if prefix is huge).

| Task | Acceptance criteria |
| --- | --- |
| P1.1 Reply model study | New `EX-###` or fast-path note: diagnose reply (`max_score` vs alternatives) on held-out positions; mechanism tests in `tests/` |
| P1.2 Candidate changes | Implement **one** primary hypothesis lane (reply eval and/or rollout utility per audit); no scatter |
| P1.3 Prefix gates | 10-game prefix on **new** seeds; kill if mean spread ≤ 0 |
| P1.4 Main panel | 40-game (or preregistered N) if prefix ≥ +5 spread; record CI in results md |
| P1.5 Promotion | If SC-1 met: update `CHAMPION_REGISTRY.md`, defaults, `DECISION_LOG` |

**Vault alignment:** Do not retune HY-001 on old 30-game set; do not rerun EX-013/014 as “new work.”

**Exit:** Champion promoted **or** documented blockers + next hypothesis (not silent inconclusive).

---

## P2 — Open-source leadership (weeks 6–14)

**Goal:** SC-2 — Mean spread **> 0** vs named OSS on agreed lexicon (ENABLE first, CSW if opponents require it).

| Task | Acceptance criteria |
| --- | --- |
| P2.1 Opponent list | Owner picks 1–2 references (e.g. Macondo version X); pinned in `docs/plan/benchmark-opponents.md` |
| P2.2 Protocol | Same bag/rack RNG contract or documented mapping; turns/time limits noted |
| P2.3 Panel | ≥ 20 games per opponent on held-out seeds; JSON + summary md |
| P2.4 Iterate | Use fast path for failed ideas; prereg for promotion claims |

**Exit:** Published summary: “we lead reference R on panel P by Δ spread (CI …).”

---

## P3 — Lexicon & fairness (weeks 10–18)

**Goal:** Human/OSS claims are not ENABLE-strawman.

| Task | Acceptance criteria |
| --- | --- |
| P3.1 CSW decision | Owner decision: vendored path vs user-supplied lexicon; legal/attribution documented |
| P3.2 Engine switch | `match_eval` / CLI can run CSW with same agents (tests for load + one fixture game) |
| P3.3 Re-benchmark | Repeat P2 on CSW if humans/OSS use CSW |

**Exit:** Strength numbers reported with **lexicon label** on every artifact.

---

## P4 — Human track (weeks 12–26)

**Goal:** SC-3 — Credible **elite-human progress** within six months (owner-defined metric locked by end of P4.1).

| Task | Acceptance criteria |
| --- | --- |
| P4.1 Metric choice | Pick one primary: (a) bot vs human-game corpus move match %, (b) spread vs expert in sim, (c) head-to-head vs recruited expert (N games), (d) other — write in `AI_Vault/experiments/human-track-prereg.md` |
| P4.2 Instrument | Pipeline to score Search on frozen positions from corpus |
| P4.3 Target | Preregistered target (e.g. “top-3 move rate ≥ X% on set S”) — numeric |
| P4.4 Report | Results md + whether six-month **human** goal is on track |

**Exit:** Honest status: on-track / behind / pivot — with numbers, not narrative.

---

## Parallel: local UI (throughout)

| Task | When |
| --- | --- |
| Keep play/analyze usable for debugging | After engine changes |
| No launch/marketing | Always out of scope |

---

## Monthly checkpoints

| Month | Expected state |
| --- | --- |
| **M1** (Nov 2026) | P0 done; P1 prefix shows positive spread or clear reply diagnosis |
| **M2** (Dec 2026) | SC-1 met **or** second hypothesis lane with kill criteria |
| **M3** (Jan 2027) | SC-2 in progress; one OSS panel complete |
| **M4** (Feb 2027) | CSW decision executed if needed for P2/P4 |
| **M5** (Mar 2027) | P4 metric live; human-track baseline measured |
| **M6** (Apr 2027) | SC-3 report; six-month retrospective in `AI_Vault/` |

---

## Risk register

| Risk | Mitigation |
| --- | --- |
| Search stays below heuristic | P1 single-lane focus; reply model (vault NEXT_ACTIONS) |
| Runtime gates block depth | Fast-path prefix; new cost knobs (cap, candidates) with **new** EX id |
| OSS protocol mismatch | Document mapping; don’t claim win on unfair setup |
| Human goal too vague | P4.1 locks metric by week 12 |
| Rigor vs speed conflict | Use spec governance table; owner sign-off in `DECISION_LOG` |

---

## Task backlog (next session)

1. **P0.1** — Draft held-out seed list (grep vault for forbidden/overfit seeds).
2. **P0.4** — Run baseline `match_eval` on fresh seeds; store JSON.
3. **P1.1** — Prereg or fast-path doc for reply-model study (align EX-036 or new id).
4. Optional: link `docs/` from `ai-vault-scrabble/README.md` (one line).

---

## Verification

Initiative success is **not** “tests green alone.” Each phase exit requires **artifact paths** cited in vault session checkpoint or `DECISION_LOG`.
