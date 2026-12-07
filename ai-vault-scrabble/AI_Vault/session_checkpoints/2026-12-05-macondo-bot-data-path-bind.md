# 2026-12-05 macondo_bot_play data-path bind

## Change

Cursor implemented `MACONDO_DATA_PATH = str(macondo_data_dir / "data")` in `macondo_bot_play` and added a regression test overriding a stale inherited path. The focused helper suite passed (24 tests). The code and test edits were reverted after the full suite failed its gate: 19 failed, 1,491 passed, 1 skipped. The root benchmark still emits stub zeros. The proposed environment binding is not present in the current source tree.

## Verification

- Focused helper tests: 24 passed.
- Full Mitsake suite after rebuilding the stale native extension: 19 failed, 1,491 passed, 1 skipped.
- Root benchmark: stub output (`Moves/Sec: 0`, `Win Rate: 0.0%`).
- Failure details are recorded in the root `RESEARCH_LOG.md`.

## Unchanged

Move selection, defaults, other launchers, M956 experiment files, champion, and NWL23 assets. No panel was run and no NWL23 data was transferred.
