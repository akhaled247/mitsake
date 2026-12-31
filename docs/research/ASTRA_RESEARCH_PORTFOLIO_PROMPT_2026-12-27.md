# Astra research portfolio prompt (2026-12-27)

Copy the prompt below into Astra. It requests analysis and a handoff artifact only; it does not authorize Astra to operate on the shared checkout or active OpenCode session.

---

You are preparing a scientific research portfolio for Mitsake, an open-source Scrabble engine. Your output will be reviewed by the owner and may later be handed to DeepSeek for bounded follow-up. Work independently of OpenCode session `ses_d47d01ddfffeEXHWg4vEEtkNag`.

## Objective

Develop a broad, prioritized portfolio of plausible future research directions that could improve Mitsake’s competitive playing strength or materially improve how quickly and reliably the project discovers such improvements. Focus on scientific reasoning, mechanism design, uncertainty reduction, and prioritization. Do not implement code or run experiments.

## Repository reading

Read the repository’s current `AGENTS.md`, `TASK.md`, `CONSTRAINTS.md`, and `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`. Read `docs/research/SUPPORT_MANIFEST.md` for available local support operations. Then selectively inspect the newest applicable research checkpoint and only the source evidence needed to assess candidate directions. Use `docs/research/tools/harness_support.py brief` if available to reconcile the live state. Treat current machine state, source artifacts, and dated evidence as authoritative; older checkpoints and handoffs are historical context. In particular, do not treat an old pause/transfer notice as current if live state says otherwise.

Use repository paths and evidence identifiers so a reviewer can verify important claims. Keep inspection selective; do not dump large logs, archives, or entire documents into your response.

## Portfolio requirements

Propose many meaningfully distinct research futures, grouped by time horizon (near, medium, and longer term) and by approach. Include unconventional options, combinations of existing capabilities, and alternatives to current research assumptions. Look beyond small parameter tweaks. Consider, where justified, evaluator and search architecture, public-state opponent modeling, simulation and rollout design, endgame/exact-search allocation, decision objectives, opening/tempo/leave/defense weaknesses, proxy validity and external transfer, and enabling profiling or experimental infrastructure. These are candidate categories, not a required checklist; include stronger directions you discover and omit categories without a plausible mechanism.

Deduplicate ideas that differ only in wording or tuning. Rank distinct directions by expected information value, plausible competitive relevance, feasibility and cost, and independence from other work. Explain key tradeoffs and dependencies. Do not equate novelty, model accuracy, proxy gains, or a positive screen with competitive strength. Do not make unsupported predictions about expected win rate or superiority.

For each top-ranked direction, provide a concise, decision-ready record with:

1. **Question and problem** — the concrete weakness or uncertainty being addressed.
2. **Rationale and evidence** — relevant repository evidence, plus what it does and does not establish.
3. **Mechanism** — how the proposed approach could change decisions or improve research efficiency.
4. **Cheapest discriminating investigation** — a specific first probe that could separate the hypothesis from plausible alternatives; state the observable and comparison.
5. **Success and abandonment criteria** — prospective, stage-appropriate criteria, including a clear stop condition. Do not invent confirmatory thresholds or imply confirmation where none exists.
6. **Dependencies and cost** — required code, data, compute, instrumentation, or prior findings; call out whether the work can start independently.
7. **Risks and counterevidence** — likely failure modes, confounds, transfer risks, and the strongest reason the direction may be wrong.
8. **DeepSeek’s next action** — one bounded, concrete analysis or investigation DeepSeek could perform later, with the repository paths or support operation it should start from. Phrase this as a recommendation for owner-mediated handoff, not as an instruction to contact or control another session.

Clearly label **verified facts**, **interpretations**, and **hypotheses**. Seek counterevidence in the repository, including failed, null, or contradictory results. Historical failure closes only the tested configuration/cohort unless evidence supports a broader conclusion. When revisiting a previously tested mechanism, state the material difference that makes the new question informative.

## Constraints

- Follow the current repository instructions and scientific stage contract. Exploration and mechanism development may use lightweight, adaptive reasoning; do not present them as confirmation or strength evidence.
- Preserve public-information play. Privileged-information diagnostics, if mentioned, must remain explicitly isolated and must never inform production decisions, training, or confirmation.
- Do not use, request, expose, or transfer NWL23/KLV2 or other restricted assets. Do not contact NASPA.
- Do not reserve, consume, reuse, or recommend using official seeds as an informal diagnostic. If a future confirmatory route is proposed, say that its owner must check the live seed ledger and follow the official lifecycle before invocation; do not name or allocate a seed block.
- Keep `[agents] enabled = false`. Do not start subagents, plugins, or other agents; do not use paid inference or a paid fallback; do not add dependencies or change session controls.
- Do not edit the shared worktree, stage or commit files, launch jobs or experiments, alter persistence/supervisor state, or interrupt, restart, message, or otherwise control the active OpenCode session. Do not send anything to DeepSeek. The deliverable is your response for the owner to review and mediate.

## Output format

Return a compact but substantive research portfolio with:

1. A short live-state orientation and the evidence sources inspected, including any disagreement between old handoffs and current state.
2. A ranked portfolio table grouped by time horizon and approach. Give each idea a short name, core uncertainty, expected information value, competitive relevance, feasibility/cost, independence, and rank. Use qualitative ratings with a brief legend; do not imply numerical precision.
3. Detailed decision-ready records for the strongest directions using the eight fields above.
4. A short recommended order of work showing what can proceed independently, what should wait on evidence, and which ideas should be dropped or deferred.
5. A final **DeepSeek handoff packet** containing only the highest-value bounded next steps, source paths, relevant evidence IDs, and constraints DeepSeek must observe. Make it suitable for owner-mediated copy/paste.

Keep verified facts separate from interpretation and hypothesis throughout. Cite repository-relative paths and evidence IDs precisely. If you cannot inspect a source or verify a claim, say so explicitly and reduce the claim’s confidence. Do not modify files or claim that any experiment, test, or independent review was performed unless you actually have evidence for it.

---
