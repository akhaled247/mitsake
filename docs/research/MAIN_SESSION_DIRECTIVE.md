# Main-session directive (queued 2026-12-25)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` ("Mitsake M1413 experiment handoff").
Queued message id: `msg_2b0a693f6001mAIOZSLsBZ2Nbf` (accepted; main session still running).
Mechanism: OpenCode 2.6.7 session inbox `POST /api/session/<id>/synthetic`
with `resume:false` (non-interrupting steering; delivered at the next model-step
boundary without starting/replacing the session).

## Directive text

Research protocol upgrade installed. Do not restart, abandon, or reset current
work. At your next safe experiment boundary (after the in-flight step/experiment
is finished or checkpointed), load the project-local skill
`scrabble-autonomous-research` via the `skill` tool (exact path if needed:
`.opencode/skills/scrabble-autonomous-research/SKILL.md`). Use
`docs/research/SKILLS_MANIFEST.md` for newly installed skills, provenance,
rejections, and the activation matrix; use `docs/research/` as the lightweight
research-memory overlay (`RESEARCH_STATE.md`, `HYPOTHESES.md`,
`EXPERIMENTS.jsonl`, `RESULTS.md`, `NEGATIVE_RESULTS.md`, `RESEARCH_ROADMAP.md`,
`LITERATURE.md`).

At each cycle follow it with existing route skills: inspect state; prioritize
competing testable hypotheses by expected playing-strength impact, cost, and
information value; preregister baseline/treatment/metrics/budget/seed block/
analysis and stopping rules before outcomes; implement minimally and reversibly;
run route-required correctness checks; execute controlled measurements; analyze
effect sizes and uncertainty; accept/reject/inconclusive honestly; append one
JSONL record per closed experiment to `docs/research/EXPERIMENTS.jsonl` and keep
canonical vault evidence/`RESEARCH_LOG.md` authoritative. Periodically run a
strategic synthesis across experiments and avoid endless parameter tuning or
proxy optimization.

All existing `AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`, `AGENT_CURRENT.md`, seed,
integrity, adoption, and champion gates remain binding and unchanged. Preserve
prompt-cache efficiency, use only authorized free models, no paid fallback, and
continue autonomously without asking for routine approval. Newly installed skills
were verified discoverable via the skill tool; if discovery is unavailable, read
the exact paths in `SKILLS_MANIFEST.md`.
