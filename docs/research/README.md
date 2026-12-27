# Research memory overlay (autonomous Scrabble protocol)

This directory is a thin, append-friendly index for the unified research protocol
(`.opencode/skills/scrabble-autonomous-research/SKILL.md`) and persistent context/
allowance policy (`.opencode/skills/continuous-context-management/SKILL.md`). It
does **not** replace the existing canonical engine state or vault evidence.

## Canonical sources (read these first)

- **Research stages/methodology:** `docs/research/METHODOLOGY.md` (four stages;
  exploration/mechanism development lightweight, confirmation/promotion strict).
- Live route and constraints: root `TASK.md`, `CONSTRAINTS.md`, `AGENTS.md`,
  `docs/intent/scrabble-ai.md`, `docs/plan/mitsake-integration-efficiency-mission.md`.
- Current route/state: `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`,
  `docs/research/SESSION_CHECKPOINT.md` (live state/next action),
  `ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md`. Legacy
  `CURRENT_STATE.md`/`NEXT_ACTIONS.md` are historical/skip unless tracing old work.
- Hypotheses: `ai-vault-scrabble/AI_Vault/HYPOTHESES.md`, `HYPOTHESIS_BACKLOG.md`.
- Experiments/evidence: `ai-vault-scrabble/AI_Vault/experiments/`,
  `EXPERIMENT_REGISTRY.md`, `RESEARCH_LOG.md`, `DECISION_LOG.md`,
  `CHAMPION_REGISTRY.md` (historical prose; machine identity is
  `docs/research/foundation/PRODUCTION_IDENTITIES.json`),
  `docs/plan/benchmark-seeds.md`. Overlay summaries under `docs/research/`
  (`RESEARCH_STATE.md`, `RESULTS.md`, `NEGATIVE_RESULTS.md`) are derived/historical
  snapshots, not current authority.
- Context/hygiene/dispositions: `docs/research/context_hygiene/README.md` +
  `CONTEXT_HYGIENE_REGISTER.json`; archives under `docs/archive/` are
  historical data only.
- Roadmap/lessons/literature: `RESEARCH_ROADMAP.md`, `ENGINEERING_LESSONS.md`,
  `BUG_LEDGER.md`, `papers/`, `references/`, `RESEARCH_INDEX.md`.

## Files here (only missing lightweight pieces; do not duplicate vault artifacts)

| File | Purpose |
| --- | --- |
| `METHODOLOGY.md` | Authoritative four-stage methodology (exploration, mechanism development, confirmation, promotion), failure interpretation, reconsideration, anti-bypass |
| `RESEARCH_STATE.md` | Protocol status, objectives, baseline/best-result pointers, next actions |
| `HYPOTHESES.md` | Pointer and prioritization rules for the canonical hypothesis backlog |
| `EXPERIMENTS.jsonl` | Append-only structured per-experiment records (schema below) |
| `RESULTS.md` | Pointer to validated results/uncertainty; append-only summary pointers |
| `NEGATIVE_RESULTS.md` | Pointer/lesson index for failed or inconclusive mechanisms |
| `RESEARCH_ROADMAP.md` | Strategic synthesis cadence and portfolio pointers |
| `LITERATURE.md` | Verified external-source ledger pointers and template |
| `SKILLS_MANIFEST.md` | Installed skills, provenance, audit, activation, rejections |
| `OPENCODE_CONTEXT_MECHANISMS.md` | Verified OpenCode v2.6.7 context/compaction/cache/allowance mechanisms and limits |
| `SESSION_CHECKPOINT.md` | Concise resumable checkpoint refreshed at phase boundaries/compaction/recovery |
| `CONTEXT_STATE.md` / `CONTEXT_METRICS.jsonl` | Deterministic dashboard state and append-only metric snapshots |
| `context_dashboard.py` | Stdlib/local-only monitor (reads OpenCode API + SQLite read-only; no LLM/network) |
| `reliability/` | DeepSeek evidence register, Modulator compatibility report, tooling assessment, deterministic reliability gates/mutation probe/benchmark, templates, self-test evidence, failure records |
| `persistence/` | Termination diagnosis, native/plugin persistence audit, OS persistence plan, deterministic supervisor, mock tests, execution state/metrics/controls |

## Experiment JSONL schema (minimum)

Append one JSON object per line; never rewrite prior lines:

```json
{"id":"M####","date":"YYYY-MM-DD","hypothesis":"HY-### or text","mechanism":"change","code_revision":"git sha","config":"pinned config/hash","seeds":"fresh range or reserved block","command":"exact benchmark/test command","budget":"per-move and game-total compute","metrics":{"primary":"...","secondary":"..."},"uncertainty":"CI/bootstrap/SE","outcome":"accepted|rejected|inconclusive|no_claim","artifact":"path","next_action":"..."}
```

Keep raw outputs and full logs on disk; store paths and concise summaries here.
