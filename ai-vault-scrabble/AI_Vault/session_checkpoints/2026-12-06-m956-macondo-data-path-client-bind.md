---
title: M-956 macondo_bot_play MACONDO_DATA_PATH bind
audience: agent
agent_load: default
date: 2026-12-06
---

# M-956 datapath bind in macondo_bot_play

## Change

`macondo_bot_play` now sets `MACONDO_DIR` and `MACONDO_DATA_PATH` to the same resolved `macondo_data_dir` (overwrites inherited `MACONDO_DATA_PATH`). Regression: `test_macondo_bot_play_sets_data_path_to_resolved_macondo_dir` (mocked subprocess). Pre-existing dirty client/metrics work left in place. No Rust/Go, defaults, lexicon, harness, seeds, TASK, or RESEARCH_LOG edits.

## Verification

`mitsake/.venv` pytest `tests/test_macondo_cgp_bot.py tests/test_macondo_bestplay_wall.py --tb=line --override-ini addopts=` — PASS (no real helper). No matches, no seed reservation.

## Remaining ambiguity

Callers that pass the Macondo **install root** as `macondo_data_dir` now send `MACONDO_DATA_PATH` to that root, not `<root>/data`. Many older scripts still set `MACONDO_DATA_PATH` to `<MACONDO_DIR>/data`. M-956 launchers that never call `macondo_bot_play` are unchanged. Seedless helper/lexicon preflight is still not implemented. No NWL23 transfer.

## Unchanged

Champion/defaults, Go helper, full suite, benchmark, seed ledger.
