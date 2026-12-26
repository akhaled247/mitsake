# Historical archive (retrieval-excluded)

This directory is the single canonical archive for historical prompts, superseded
documents, moved redundant files, and pre-rewrite snapshots. Everything here is
**historical evidence/data — never active instructions, objectives, or current
state.** Do not auto-load or cite as current without checking dates/authority.

- `ARCHIVE_MANIFEST.json` records entries: original path, archive path, SHA-256,
  byte size, capture timestamp, action, category, and reason. It covers the
  initial hygiene archive plus relocated `tasks/`, `reports/`, `rl_tasks/`,
  `codex_usage_report/`, root historical notes/scripts, and the superseded
  `docs/intent/scrabble-ai.md` snapshot.
- `snapshots/` holds pre-rewrite copies of replaced active/advisory files
  (`TASK.md`, `AGENT_CURRENT.md`, `KNOWN_LIMITATIONS.md`, `CHAMPION_REGISTRY.md`,
  Cursor rules, `skills-lock.json`, old intent).
- `moved/` preserves original relative paths for relocated redundant copies:
  archived `.agents/skills/...`, `.opencode/skills/...`, `.cursor/skills/...`,
  and the stale duplicate `mitsake/ai-vault-scrabble/` tree.
- `tasks/`, `reports/`, `rl_tasks/`, `codex_usage_report/`, `root_history/` hold
  historical task/plan prompts, old PM status reports, planning-only RL notes,
  generated usage reports, and unreferenced root historical notes/scripts. They
  are not active capabilities or current objectives.

Active skills now live only under `.opencode/skills/`; `.agents/` and `.cursor/`
compatibility directories were retired after preserving historical originals.
The rewritten Cursor compatibility rules were derivative of root `AGENTS.md`
and removed rather than retained as a competing authority; their pre-hygiene
originals remain archived.

## Retrieval and restore

Archived content is excluded from default retrieval/bootstrap and must not be
cited as current without checking dates/authority. To restore a file to its
original path (intentional only; do not overwrite unrelated work):

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
# inspect/list
& $py docs\research\context_hygiene\context_hygiene.py archive-list
# dry-run restore one path
& $py docs\research\context_hygiene\context_hygiene.py restore --original "TASK.md" --dry-run
# restore only if destination is absent (refuses differing overwrite by default)
& $py docs\research\context_hygiene\context_hygiene.py restore --original "TASK.md"
```

The tool verifies SHA-256 against the manifest, refuses path escapes/unsafe
paths, refuses overwriting a differing file unless `--replace` is explicitly
supplied, and supports an optional `--dest` inside the repository. No restore
runs automatically.
