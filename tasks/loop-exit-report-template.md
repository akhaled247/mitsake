# Loop exit report (required)

When a **constraint-gated development loop** ends (`LOOP|status=HALTED|...` or initiative **DONE**), every agent-facing summary to the owner must end with the two sections below. Technical packets (`LOOP|...`, `DONE|...`) and vault checkpoints stay as today; this is the **human-readable** closing block.

**Canonical example:** [§ EX-044 S2 halt (2026-10-17)](#example-ex-044-s2-halt-2026-10-17) — match this tone and depth unless the owner asks otherwise.

Referenced from: `tasks/prompt-s2-constraint-gated-loop.md`, `ai-vault-scrabble/AI_Vault/COMMS_PROTOCOL.md` § Loop exit report.

---

## Required structure

Copy these headings exactly (content is initiative-specific):

### Plain language summary

- What we were trying to do and why (one short paragraph).
- What actually ran (scope, not every file).
- Outcome in everyday terms (pass, stop, reject, halt) with **only the numbers that matter** for the decision.
- What we are **not** claiming (e.g. no strength result after runtime STOP).
- Test / gate health in one line if relevant.

### What you should do next

- **3–5 numbered actions**, ordered by priority.
- Each item is concrete: prereg, new `EX-###`, owner decision, or explicit “wait / nothing until …”.
- Call out anything that needs **your** choice vs what the agent can do in a follow-up session.
- If the loop HALTED, state what would **resume** the initiative (not generic “continue the loop”).

---

## Example: EX-044 S2 halt (2026-10-17)

### Plain language summary

We were trying to see whether giving the search bot more “thinking time” (more candidate moves and more random rollouts per turn) would make it stronger against the built-in heuristic opponent, using fresh game seeds registered for experiment EX-044.

Before a real 10-game trial, the vault requires a short timing check: play a few games with the current settings and a few with the heavier settings, then estimate how long a full 40-game study would take. That conservative estimate came out at about **93 minutes**, against a **20-minute** ceiling for this project. The heavier settings are slow on the Python move generator and vary a lot from game to game, so the gate failed by a wide margin.

We **stopped there**, as preregistered: no prefix panel, no 40-game run, and **no claim** that the change helps or hurts playing strength. Macondo (open-source) retests were **not** started, because your defaults require an internal signal first and you declined an “OSS-only” bet without that.

The automated test suite still passes. The only optional item left on the S2 list is a small Quackle documentation spike, which this session did not run.

### What you should do next

1. **Do not rerun EX-044 as-is** on 8×6 + paired trials without a new prereg; `D-044` records STOP_AT_RUNTIME_GATE (`EX-044_simulation_budget_results.md`).
2. **Choose the next strength lane:** either preregister **EX-045** (bounded depth-2, sequential default) with its own runtime probe, or a **new `EX-###`** with a smaller budget (fewer candidates/trials) and/or `SCRABBLE_NATIVE=1` timing before any prefix claim.
3. **Say explicitly if you want EX-046 Macondo prefix anyway** (overrides OSS-only default); otherwise SC-2 stays blocked until a future internal prefix passes SC-INT.
4. **Optional:** approve **S2-9** Quackle lexicon spike if you want opponent documentation without a strength claim.
5. **To resume the S2 loop in Agent:** point at `tasks/prompt-s2-constraint-gated-loop.md` with the chosen lane (e.g. “prereg EX-045 only”) so the next session does not replay EX-044 probe.
