---
title: Context compaction Phase 1
audience: agent
agent_load: optional
---

# 2026-12-05 context compaction Phase 1

Routing slim + maps + index ignore. No engine, seed, champion, or experiment-byte changes. `tasks/todo.md` / `tasks/plan.md` untouched (M952 ACTIVE).

## Preserve

| Original | Copy / locator |
| --- | --- |
| `AGENT_CURRENT.md` (47926 bytes) | `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.md` SHA-256 `1EEF9FB4467801EE7D58A7FE8B8209AD9A9CE3BF31F75AB8E659839D1F18D584` |
| Restore steps | `session_checkpoints/2026-12-05-AGENT_CURRENT-pre-slim.RESTORE.md` |

## Added

- `AGENTS.md`, `mitsake/AGENTS.md`, `ai-vault-scrabble/AGENTS.md`
- `.cursorindexingignore`
- `docs/context/README.md`
- Slim `AGENT_CURRENT.md` still names M952 checkpoint `2026-12-05-M951-M952-transition.md`

## Next (not this slice)

Phase 2 catalog; Phase 3 one closed-batch archive rehearsal. Reindex Cursor after pulling `.cursorindexingignore`.
