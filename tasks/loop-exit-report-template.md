# Loop exit report (required)

When a **constraint-gated development loop** ends (`LOOP|status=HALTED|...` or initiative **DONE**), the agent’s **final chat reply** must include the two sections below. Technical packets (`LOOP|...`, `DONE|...`) and vault checkpoints stay as today.

**Canonical examples:** [EX-044 runtime halt](#example-ex-044-s2-halt-2026-10-17) · [NWL23 rung 12 halt](#example-nwl23-rung-12-halt-2026-10-18-session-70)

Referenced from: `tasks/prompt-s2-constraint-gated-loop.md`, `ai-vault-scrabble/AI_Vault/COMMS_PROTOCOL.md` § Loop exit report.

---

## How to write it (readability)

Use the exact section headings below. Inside each section:

1. **Lead with the verdict** — one or two sentences: halted, passed, stopped at runtime gate, etc.
2. **Break up long paragraphs** — prefer short paragraphs (2–4 sentences) or bullets; one idea per bullet.
3. **Separate numbers from narrative** — put spreads, walls, and gate labels in a small list or table so the eye can scan them.
4. **Mean spread always includes 95% CI** — from artifact `spread_ci95` (paired game spreads). Example: **+48.9** (95% CI **−12.1** to **+109.9**). For ladder gates, call out **CI lower** when it matters (`significant_win` needs CI lower **> 0**). If there is no spread (runtime STOP only), say so — do not show a lone mean.
5. **Define terms once** — e.g. “prefix panel (10 games on fresh seeds)” then use the short form.
6. **Keep technical terms when they matter** — `significant_win`, `EX-###`, `equity_lead_floor` are fine; tie each to what it *means* for the decision (“CI still crossed zero → we can’t claim a ladder clear”).
7. **“Not claiming” gets its own bullets** — do not bury disclaimers in the middle of results.

---

## Required structure

Copy these headings exactly:

### Plain language summary

Suggested flow (adapt as needed):

- **Bottom line** — halt / done / stop; blocked on what.
- **Goal** — what we were trying and why (brief).
- **What ran** — experiments, probes, code touched; scope only.
- **Results** — gate labels and the few metrics that drove the decision.
- **What we are not claiming** — strength, adoption, ladder advance, etc.
- **Tests** — one line (e.g. pytest exit 0).

### What you should do next

- **3–5 numbered steps**, highest priority first.
- Each step: **action** + **artifact or command** where helpful + **who** (you decide vs agent can run next session).
- If **HALTED**, end with one line: **what unblocks** the initiative (specific hypothesis or owner choice — not “continue the loop”).

---

## Example: EX-044 S2 halt (2026-10-17)

### Plain language summary

**Bottom line:** We **stopped at the runtime gate**. Heavier search settings are too slow for a full 40-game study under vault rules; we did **not** measure whether they improve strength.

**Goal:** Test whether more candidate moves and more rollout trials per turn (EX-044) beat the heuristic opponent on fresh seeds.

**What ran**

- Timing probe only: a few games at champion settings vs a few at 8 candidates × 6 trials (paired trials).
- No 10-game prefix, no 40-game main — stop was preregistered when the time estimate fails.

**Results**

| Check | Outcome |
| --- | --- |
| Conservative 40-game wall estimate | **~93 min** |
| Project ceiling | **20 min** |
| Strength | **No result** (gate failed before panels) |
| Macondo retest | **Not started** (needs internal signal first) |

**What we are not claiming**

- That 8×6 helps or hurts play.
- That EX-044 “almost worked” — the probe failed by a wide margin on wall time.

**Tests:** Suite still green; S2 Quackle doc spike optional and not run this session.

### What you should do next

1. **Do not rerun EX-044 as-is** — recorded as `STOP_AT_RUNTIME_GATE` in `D-044` / `EX-044_simulation_budget_results.md`.
2. **Pick the next lane:** preregister **EX-045** (depth-2, sequential) with its own probe, **or** a new **EX-###** with a smaller budget and/or native timing — **your** choice of direction.
3. **Say if you want a Macondo prefix anyway** (EX-046-style); otherwise SC-2 stays blocked until an internal prefix passes SC-INT.
4. **Optional:** approve S2-9 Quackle lexicon spike for docs only.
5. **Resume S2 in Agent** by naming the lane in the prompt (e.g. “prereg EX-045 only”) so the next session does not replay the EX-044 probe.

**Unblocks when:** a new preregistered experiment passes **runtime gate** and then **SC-INT** on a prefix panel.

---

## Example: NWL23 rung 12 halt (2026-10-18 session 70)

### Plain language summary

**Bottom line:** The NWL23 ladder initiative is **halted at rung 12** (`macondo-level5-prob`). Rungs 1–11 are formally cleared; simming and elite steps were **not** started because the plan requires rung 12 first.

**Goal:** Clear rung 12 with single-knob **EX-###** panels on the equity-static ladder court (`equity_lead_floor=1e9`), then continue to simming bots and elite.

**What ran**

- **EX-143–146** vs level-5 on new seed blocks (union candidate pool, 8 equity candidates, 20-game mains, one combined court tweak).
- **N-50:** one timing game vs `macondo-simming` (~104 s/game).
- Vault disposition, seeds, registry; **no** champion default change.

**Results**

| EX | Change | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-143 | union pool, 20g | **+23.9** (−11.8 to +59.6) | ambiguous |
| EX-144 | 8 candidates, 10g | **+48.9** (−12.1 to +109.9) | ambiguous |
| EX-145 | 8 candidates, 20g | **+31.2** (−21.2 to +83.5) | ambiguous |
| EX-146 | union + 8 candidates, 20g | **+3.2** (−43.5 to +49.8) | ambiguous |

`significant_win` needs mean ≥ +8 **and** CI lower **> 0** — none of these met that (every CI spans zero).

**Mechanism (why “more rollouts” wasn’t tried):** With `equity_lead_floor=1e9`, search effectively picks **top equity among listed candidates**; rollout overrides do not stick. Depth-2 cannot be combined with that floor in code. So rung 12 is mostly about **candidate set and equity**, not Monte Carlo depth.

**What we are not claiming**

- Rung 12 cleared (best prefix EX-144: **+48.9**, 95% CI **−12.1** to +109.9 — still inconclusive).
- That union pool or k=8 should become defaults.
- Simming or elite outcomes — only a runtime sniff for simming.

**Tests:** `pytest` **342 passed**, 1 skipped.

### What you should do next

1. **Preregister EX-147+** aimed at **move-gen / equity parity vs Macondo level-5**, or a **narrow** partial-floor rollout experiment (accept tail-risk like EX-141) — agent can draft prereg; **you** choose how much risk.
2. **Do not adopt** union pool or k=8 from prefix means alone (EX-145 regressed vs EX-144 on held-out seeds).
3. **After a true rung-12 clear:** SC-RUN each simming opponent, then formal rungs 13–17, then elite panel on new seeds.
4. **Optional owner call:** opponent-specific court kwargs for level-5 only vs keeping one frozen court for all rungs.
5. **Resume the initiative** with a concrete prompt (e.g. “EX-147 move-gen audit prereg only”) — not “keep trying the same knobs.”

**Unblocks when:** an **EX-###** panel vs `macondo-level5-prob` returns **`significant_win`** on preregistered seeds.
