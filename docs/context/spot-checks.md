---
title: Catalog spot-checks
audience: agent
agent_load: optional
---

# Phase 2 retrieval audit

Catalog rows are **paths**, not results. Each check: grep `catalog-ids.jsonl` (or use the listed path), then open the original.

| # | Kind | Catalog / map | Original opened | File exists |
| --- | --- | --- | --- | --- |
| 1 | Current impl task | `M-952` | `ai-vault-scrabble/AI_Vault/experiments/M-952_symmetric_root_support_preregistration.md` | yes |
| 2 | Historical local success (not strength) | `EX-251` | `ai-vault-scrabble/AI_Vault/experiments/EX-251_movegen_context_cache_disposition.md` | yes |
| 3 | Negative / failed advancement | `M-951` | `ai-vault-scrabble/AI_Vault/experiments/M-951/results.md` | yes |
| 4 | Protocol / integrity failure | `M-906` | `ai-vault-scrabble/AI_Vault/experiments/M-906/integrity_stop_diagnosis.md` | yes |
| 5 | Superseded instruction | (checkpoint, not an EX id) | `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-22-integration-resume.md` | yes |
| 6 | External citation | (lexicon, not an EX id) | `mitsake/lexicons/NWL23_ATTRIBUTION.txt` → `AI_Vault/experiments/NWL23_lexicon_export_note.md` | yes |
| 7 | Rung-pass ≠ package / efficiency | (mission, not an EX id) | `docs/plan/mitsake-integration-efficiency-mission.md` § Efficiency evaluation | yes |

Lookup:

```text
Select-String -LiteralPath docs/context/catalog-ids.jsonl -Pattern '"id":"M-952"'
```

Rebuild: `python docs/context/build_catalog.py`
