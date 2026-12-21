# Context map

Entry for agents and humans. **Originals are the evidence.** This page and `catalog-*.jsonl` are navigation only.

## Current authority

| Need | Path |
| --- | --- |
| Mission | `docs/plan/mitsake-integration-efficiency-mission.md` |
| Constraints | `CONSTRAINTS.md` |
| Agent map | `AGENTS.md` |
| Load / skip map | `ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md` |
| LOOP / next | root `TASK.md` then `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` (`tasks/todo.md` is supporting) |
| Active checkpoint | named in `AGENT_CURRENT.md` |
| Gap matrix | `docs/plan/mitsake-integration-efficiency-gap-matrix.md` |
| Seeds | `docs/plan/benchmark-seeds.md` |
| Compaction plan | `docs/plan/ai-context-compaction.md` |
| Lossless cleanup contract | `docs/plan/cleanup-agent-instructions.md` |

## Experiment catalog

Rebuild: `python docs/context/build_catalog.py` (filenames and byte sizes only).

| File | Use |
| --- | --- |
| `catalog-ids.jsonl` | One line per `M-###` / `EX-###`; `nav_paths` / `md_paths` |
| `catalog-files.jsonl` | One line per file under `experiments/` |
| `catalog-gaps.json` | Present min/max and missing **filename** ranges (not negatives) |
| `catalog-unmatched.jsonl` | Files with no `M-` / `EX-` id in the path |
| `catalog-meta.json` | Counts and generation time |
| `spot-checks.md` | Seven retrieval audits |

Do not load these catalogs at bootstrap. Grep one id, then open that original.

## History

Pre-slim routing diary (verbatim): `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md`.

## Bootstrap

Follow `AGENT_LOAD_RULES.md`. Skip archives, vault `CURRENT_STATE.md` / `NEXT_ACTIONS.md`, and bulk experiments unless a named ID requires them. No file-count or character-count cap.
