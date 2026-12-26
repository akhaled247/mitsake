# Historical context archive

This directory preserves byte-exact copies or relocations of material removed
from the active instruction/retrieval surface. Everything here is **historical
evidence/data — never active instructions, objectives, or current state.**

- `ARCHIVE_MANIFEST.json` records every entry: original path, archive path,
  SHA-256, byte size, capture timestamp, action, category, and reason.
- `snapshots/` holds pre-rewrite copies of replaced authority/advisory files
  (`TASK.md`, `AGENT_CURRENT.md`, `KNOWN_LIMITATIONS.md`,
  `CHAMPION_REGISTRY.md`, Cursor rules, `skills-lock.json`).
- `moved/` preserves original relative paths for relocated redundant copies:
  - `mitsake/ai-vault-scrabble/` (stale duplicate vault tree)
  - archived `.agents/skills/...`, `.opencode/skills/...`, `.cursor/skills/...`

## Retrieval and restore

Archived content is not indexed/automatically loaded and must not be cited as
current without checking dates/authority. To restore a file to its original path
(only when intentional and not overwriting unrelated work):

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
# inspect/list
& $py docs\research\context_hygiene\context_hygiene.py archive-list
# dry-run restore one path
& $py docs\research\context_hygiene\context_hygiene.py restore --original "TASK.md" --dry-run
# restore only if destination is absent (refuses differing overwrite by default)
& $py docs\research\context_hygiene\context_hygiene.py restore --original "TASK.md"
```

The tool verifies SHA-256 against the manifest, refuses path escapes, refuses
overwriting a differing file unless `--replace` is explicitly supplied, and
supports an optional `--dest` outside active paths. No restore runs automatically.
