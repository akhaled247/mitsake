# Research memory and support overlay

This directory indexes research memory and deterministic support. It does not
replace engine state or vault evidence. Use the fresh-session bootstrap
[`../../TASK.md`](../../TASK.md), root [`../../AGENTS.md`](../../AGENTS.md), and
[`SUPPORT_MANIFEST.md`](SUPPORT_MANIFEST.md) first.

## Canonical pointers

- **Operating mandate / boundaries:** `AGENTS.md`, `CONSTRAINTS.md`, owner
  mission `docs/plan/mitsake-integration-efficiency-mission.md`.
- **Current bootstrap/state:** `TASK.md`, `AGENT_CURRENT.md`,
  `harness_support.py brief`; the older `SESSION_CHECKPOINT.md` and
  `docs/archive/` are recoverable/historical state, not compulsory bootstrap.
- **Stage methodology:** `METHODOLOGY.md` (exploration, mechanism development,
  confirmation, promotion; stage-proportional evidence and anti-bypass).
- **Support operations:** `SUPPORT_MANIFEST.md`, `docs/research/tools/`,
  `docs/research/discovery/tools/`, `docs/research/reliability/`,
  `docs/research/foundation/`, `docs/research/support/`.
- **Evidence/identity/limits:** vault originals under
  `ai-vault-scrabble/AI_Vault/experiments/`, `docs/research/EXPERIMENTS.jsonl`,
  `docs/research/foundation/PRODUCTION_IDENTITIES.json`,
  `docs/research/foundation/REMEDIATION_REGISTER.json`,
  `ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md`,
  `docs/plan/benchmark-seeds.md`.
- **Historical handoffs/directives:** `MAIN_SESSION_*`, `HANDOFF_TO_*`, and old
  transition notes record past context only; they are not current instructions
  and do not override `AGENTS.md`, `TASK.md`, or `CONSTRAINTS.md`.
- **Skills:** active bodies under `.opencode/skills/`; provenance and activation
  in `SKILLS_MANIFEST.md`. Load only on demand.
- **Context hygiene:** `docs/research/context_hygiene/README.md` +
  `CONTEXT_HYGIENE_REGISTER.json`; verified archives under `docs/archive/`.

## Optional memory files

| File | Use |
| --- | --- |
| `METHODOLOGY.md` | Stage contract and claim integrity |
| `SUPPORT_MANIFEST.md` | Immediate support command manifest |
| `EXPERIMENTS.jsonl` | Append-only structured experiment summary (derived apparatus, not raw proof) |
| `HYPOTHESES.md` | Pointer to canonical hypothesis registers |
| `RESULTS.md`, `NEGATIVE_RESULTS.md`, `RESEARCH_ROADMAP.md`, `RESEARCH_STATE.md` | Historical/derived overlays; verify against originals; never treat closures as unconditional bans |
| `STAGE_AWARE_REFORM_REPORT.md`, `STAGE_AWARE_TRANSITION_2026-12-27.md` | Historical 2026-12-27 stage-aware reform; superseded by current autonomy-first bootstrap where they differ |
| `SESSION_CHECKPOINT.md` | Older detailed checkpoint retained for recovery; not a default read |
| `SKILLS_MANIFEST.md` | Skill provenance/consolidation notes |
| `OPENCODE_CONTEXT_MECHANISMS.md` | Verified OpenCode context/compaction/cache behavior |

## Append-only experiment summary schema (minimum)

```json
{"experiment":"M####","date":"YYYY-MM-DD","hypothesis":"...","mechanism":"...","code_revision":"git sha","config":"pinned config/hash","seeds":"fresh range or local/no official seeds","command":"exact command","budget":"per-move/game-total","metrics":{"primary":"..."},"uncertainty":"CI/bootstrap/SE","outcome":"...","artifact":"path","next_action":"..."}
```

Raw outputs stay on disk; summaries point to original paths. Exploration and
mechanism-development records may instead use the lightweight templates/CLI in
`docs/research/reliability/`.
