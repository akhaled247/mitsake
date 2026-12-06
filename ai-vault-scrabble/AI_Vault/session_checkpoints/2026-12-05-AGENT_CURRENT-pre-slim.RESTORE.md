---
title: AGENT_CURRENT pre-slim restore map
audience: agent
agent_load: skip
---

# Restore map — AGENT_CURRENT diary

| Field | Value |
| --- | --- |
| Original path | `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` |
| Exact copy | `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md` |
| Bytes | 47926 |
| SHA-256 | `1EEF9FB4467801EE7D58A7FE8B8209AD9A9CE3BF31F75AB8E659839D1F18D584` |
| Reason | Phase 1 context slim 2026-12-05; originals not deleted |

Restore (overwrite current routing file):

```text
Copy-Item -LiteralPath ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md -Destination ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md
```

Verify: `Get-FileHash` of destination equals the SHA-256 above.
