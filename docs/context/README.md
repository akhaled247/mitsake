# Context map and source-of-truth index

Entry for agents and humans. **Originals are the evidence.** This page and the
`catalog-*.jsonl` files are navigation/derived views only; they never replace
original artifacts. Authority order and untrusted-data rules are in root
[`AGENTS.md`](../../AGENTS.md); dispositions/verification are in
[`docs/research/context_hygiene/README.md`](../research/context_hygiene/README.md).

## Current authority (one source per responsibility)

| Responsibility | Authoritative source | Notes / freshness |
| --- | --- | --- |
| Owner mission/objective | `docs/plan/mitsake-integration-efficiency-mission.md` | owner directive |
| Hard gates / validation / adoption | `CONSTRAINTS.md` | policy |
| Agent authority / roles / VCS | `AGENTS.md` + `docs/research/workflow/VERSION_CONTROL_POLICY.md` | autonomy-first mandate; hooks enforce VCS |
| Current research task/bootstrap | `TASK.md` | concise fresh-session start; historical snapshot in archive |
| Support capability map | `docs/research/SUPPORT_MANIFEST.md` | intent → validated deterministic invocation; `harness_support.py verify` |
| Current routing summary | `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` | concise; no diaries |
| Load / skip policy | `ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md` | bootstrap + skip map |
| Live operational state / next action | `docs/research/SESSION_CHECKPOINT.md` + `docs/research/persistence/EXECUTION_STATE.json` | main-owned/refreshed at boundaries; verify before acting |
| Production/comparator/historical champion identities | `docs/research/foundation/PRODUCTION_IDENTITIES.json` | machine-readable; generated snapshot |
| Champion prose reconciliation | `ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md` | historical record only; points to machine identity |
| Current limitations/restrictions | `docs/research/foundation/REMEDIATION_REGISTER.json` + `ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md` | register is main-owned live authority |
| Remediation status | `docs/research/foundation/REMEDIATION_REGISTER.json`; derived `FOUNDATION_HEALTH.json` | derived health labels freshness/unknown |
| Seed dispositions | `docs/plan/benchmark-seeds.md` | never reuse consumed/retired blocks |
| Experiment evidence | `ai-vault-scrabble/AI_Vault/experiments/` originals + `docs/research/EXPERIMENTS.jsonl` | originals authoritative; derived summaries labeled |
| Negative results/history | vault originals, `RESEARCH_LOG.md`, `NEGATIVE_RESULTS.md` (derived overlay) | verify original path/date/config |
| Skill activation/provenance | `docs/research/SKILLS_MANIFEST.md` + `CONTEXT_HYGIENE_REGISTER.json` | archived skills unavailable |
| Context hygiene/contamination register | `docs/research/context_hygiene/README.md` + `CONTEXT_HYGIENE_REGISTER.json` | deterministic check via `context_hygiene.py` |
| Historical snapshots/archives | `docs/archive/ARCHIVE_MANIFEST.json` + `docs/archive/README.md` | data only; explicit restore; never active instructions |

Do not maintain independently editable duplicate copies of these facts. Derived
summaries must state their source and freshness, and must not override originals.

## Default bootstrap

Follow `AGENT_LOAD_RULES.md`: read root `AGENTS.md` (auto-loaded), `TASK.md`,
`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, `AGENT_LOAD_RULES.md`,
`CONSTRAINTS.md`, and use `docs/research/SUPPORT_MANIFEST.md` / `harness_support.py brief`
for state and tools; then only named evidence for the current question. The old
`docs/research/SESSION_CHECKPOINT.md` is recoverable history, not a compulsory
bootstrap read. Keep default bootstrap small; do not load full archives, bulk
logs, full experiment tree, or all skill bodies.

## Experiment catalog

Rebuild: `python docs/context/build_catalog.py` (filenames and byte sizes only).

| File | Use |
| --- | --- |
| `catalog-ids.jsonl` | One line per `M-###` / `EX-###`; `nav_paths` / `md_paths` |
| `catalog-files.jsonl` | One line per file under `experiments/` |
| `catalog-gaps.json` | Present min/max and missing filename ranges (not negatives) |
| `catalog-unmatched.jsonl` | Files with no `M-` / `EX-` id in the path |
| `catalog-meta.json` | Counts and generation time |
| `spot-checks.md` | Retrieval audits |

Do not load these catalogs at bootstrap. Grep one ID, then open the original.

## Historical archive and superseded routing

- `docs/archive/README.md` and `ARCHIVE_MANIFEST.json` record every
  archived/moved file, original path, SHA-256, and restore procedure.
- Archived pre-hygiene `TASK.md`, `AGENT_CURRENT.md`, `KNOWN_LIMITATIONS.md`,
  `CHAMPION_REGISTRY.md`, old intent, stale duplicate vault tree, Cursor rules,
  skill lock, historical tasks/reports/RL notes/root prompts, and archived
  skills are **not active instructions/current state**.
- `docs/archive/tasks/todo.md` and `docs/archive/tasks/plan.md` are supporting
  historical snapshots; stale LOOP/phase strings never override `TASK.md` or
  live checkpoint.
- Active agent capabilities live under `.opencode/` only; `.agents/` and
  `.cursor/` were retired/reorganized into that active surface/archive.
- Historical routing diary: `ai-vault-scrabble/AI_Vault/session_checkpoints/`.
  Read only an explicitly named checkpoint/artifact.
