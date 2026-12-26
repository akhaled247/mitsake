# AGENTS.md (ai-vault-scrabble)

## Navigation

- Up: [`../AGENTS.md`](../AGENTS.md)
- L0: [`AI_Vault/AGENT_LOAD_RULES.md`](AI_Vault/AGENT_LOAD_RULES.md)
- Route: [`AI_Vault/AGENT_CURRENT.md`](AI_Vault/AGENT_CURRENT.md)

## Storage ≠ retrieval

Keep experiment bytes on disk. Load the **named** files the live LOOP or checkpoint points at (not the whole experiments tree).

| Kind | Default |
| --- | --- |
| `AI_Vault/experiments/**/*.md` | On-demand (prereg, disposition, results) |
| `AI_Vault/experiments/**/*.{json,jsonl,log,npz,pt,zip,txt}` | Originals; **index-excluded**; Read only by exact path |
| `AI_Vault/session_checkpoints/` | One file named in `AGENT_CURRENT.md` |
| `agent_load: skip` | Never bootstrap |

Do not grep the experiments tree on session start. Catalog: [`../docs/context/README.md`](../docs/context/README.md). Lookup: grep one id in `docs/context/catalog-ids.jsonl`.

## Writes

New bulky dumps: prefer gitignored artifact dirs + a short `results.md` pointer. Do not append diaries onto `AGENT_CURRENT.md`.

## Version control

Experiment and evidence commits follow the root [`../docs/research/workflow/VERSION_CONTROL_POLICY.md`](../docs/research/workflow/VERSION_CONTROL_POLICY.md): Conventional Commits, explicit staging of only the intended evidence artifacts, provenance preservation, and no co-authorship or AI attribution.
