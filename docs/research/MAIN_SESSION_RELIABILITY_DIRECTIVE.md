# Main-session reliability directive (queued 2026-12-26)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` ("Mitake Dev with DeepSeek 1214", formerly M1413 handoff).
Queued message id: `msg_2b28d54d9001R5yeJXk81OhpW3` (queued 2026-12-26; main session
was idle after 1 compaction with context ~4.7%; inbox pending=1; no wake/restart).
Mechanism: OpenCode 2.6.7 session inbox `POST /api/session/<id>/synthetic`
with `resume:false` (non-interrupting; queues for next safe turn without waking).

## Directive text

DeepSeek reliability protocol installed. Do not interrupt, reset, or discard
current work. At your next safe experiment boundary, load the project-local skill
`deepseek-research-reliability` via the `skill` tool (exact path:
`.opencode/skills/deepseek-research-reliability/SKILL.md`), alongside the updated
`scrabble-autonomous-research` / `continuous-context-management` protocols. Use
risk-tiered verification: requirements-to-test matrix, discriminating tests and
isolated mutation probes, post-edit verification on the final revision,
evidence-backed claims, fresh-context/adversarial review proportional to risk,
bounded repair, and the deterministic scripts/templates in
`docs/research/reliability/`. Apply it to consequential experiments,
implementation, test changes, math derivations, correctness failures, and
acceptance decisions; do not load it every turn or add a large permanent prompt.
Modulator was audited but not activated; do not install plugins/dependencies or
enable paid inference without explicit user authorization. Evidence and
compatibility details: `docs/research/reliability/`. Preserve all existing gates,
seeds, constraints, and autonomous research work.
