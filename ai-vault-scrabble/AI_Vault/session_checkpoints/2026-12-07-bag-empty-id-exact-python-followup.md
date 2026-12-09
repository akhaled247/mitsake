---
title: Bag-empty ID exact Python follow-up (fixture + JSONL audit + isolated pytest)
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 bag-empty ID exact Python follow-up

No engine/default/native source change. No commit. Screen not rerun. JSONL and prereg not rewritten.

## Files changed

- `mitsake/tests/test_bag_empty_id_exact_bridge.py` — dedicated empty-bag fixture for the native-hook test only.
- `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-07-bag-empty-id-exact-profile.md` — JSONL audit note + T* descriptive sections only.
- This file.

Not changed: `native_bridge.py`, Rust, SearchAgent, defaults, `TASK.md`, `RESEARCH_LOG.md`, JSONL, prereg, `profile.py`, `_hook_cats_position()`, `_game_with_tiles`.

## Dedicated fixture

Local helper `_hook_cats_native_empty_bag()` in the bridge test file (not `_hook_cats_position`).

- Board: CAT at (7,6)/(7,7)/(7,8). Side-to-move rack `[Tile(S)]` so CATS at 7,9 remains a legal play.
- Player 1 rack: `[Tile(E), Tile(E), Tile(E), Tile(?, True), Tile(?, True)]`. Combined rack tiles remain 6.
- Both physical blanks stay in racks; leftover dump therefore cannot place unassigned `?` on the board.
- Empty bag (`game.bag == []`), unfinished, `assert_tile_invariant()` after build, `pack_board_cells(game.board)` succeeds.
- Tiny lexicon `WORDS` from `tests/test_endgame.py`.
- Monkeypatched bridge tests and eligibility tests still use `_hook_cats_position()`.

This is a test-fixture fix only. It does not change engine behavior.

## Isolated native confirmation

- Interpreter: `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`
- Isolated site: `C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site`
- `scrabble_native.__file__`: `C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site\scrabble_native\__init__.py`
- `mitsake/.venv` `.pyd` not written. Snapshot unchanged: `mitsake\.venv\Lib\site-packages\scrabble_native\scrabble_native.cp313-win_amd64.pyd` LastWriteTimeUtc `2026-12-07T17:13:50.6599961Z` size `2931200` before and after.
- No `maturin develop`. `CARGO_TARGET_DIR` unset for pytest.

## Exact commands

Focused:

```
cd C:\GitHub\scrabble\mitsake
$env:PYTHONPATH = "C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site;C:\GitHub\scrabble\mitsake"
Remove-Item Env:CARGO_TARGET_DIR -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m pytest tests/test_bag_empty_id_exact_bridge.py --tb=short --override-ini addopts= -q
```

Full:

```
cd C:\GitHub\scrabble\mitsake
$env:PYTHONPATH = "C:\Users\abdul\AppData\Local\Temp\bag-empty-id-exact-20261207-172151\isolated_site;C:\GitHub\scrabble\mitsake"
Remove-Item Env:CARGO_TARGET_DIR -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Exact focused pytest output

```
........                                                                 [100%]
8 passed in 0.27s
```

Exit 0.

## JSONL audit (raw JSONL only; screen not rerun)

Timed solve rows (`record_type=solve`, `warmup=false`, arm in {control,treatment}, `wall_ms` present): **290** (145 control + 145 treatment; 29 positions × 5 repeats × 2).

| Gate | True/False | Support |
| --- | --- | --- |
| 1. 100% legal both arms | **True** | 290/290 legal; 0 illegal |
| 2. Treatment legal every timed call | **True** | 145/145 treatment legal |
| 3. No treatment wall > 5250 ms | **True** | overrun count 0; max treatment wall_ms 5002.319 |
| 4. 290/290 timed | **True** | 290 |
| 5. R* control exact complete; R* regret all 0 | **True** | 40/40 control `exact_solves==1`, fallback 0, complete; 40/40 pair_integrity regret 0 |
| 6. T* descriptive only — no oracle | **True** | 0 target `score_diff` on solves; 0 target pair regret/agreement fields |

JSONL `summary.status` **GO_FURTHER_DIAGNOSTIC**. Integrity 1–6 True. Status not changed (JSONL agrees).

## T* summaries added to result MD

Amended `2026-12-07-bag-empty-id-exact-profile.md` only. Existing primary T* wall table kept after JSONL verification (geomean **18.559334**, CI **[12.144377, 27.182893]**, worst **63.267414**). `target_cpu` geomean **18.475368**, CI **[12.093104, 26.960469]**.

T* treatment n=105:

- completed_depth: 0→10, 2→50, 3→10, 4→5, 6→11, 7→14, 8→5
- slowroll_stop: none 10, consecutive_pv 19, sure_win_out 0, deadline 76
- greedy_leaves: sum 519672, median 4614, min 3, max 13906
- complete 29 / fallback 10 / incomplete-not-fallback 66
- `target_nodes` ratio undefined (control T* nodes non-positive). Treatment nodes: sum 1932777, median 18854, min 1904, max 47276

## Exact full pytest summary

```
1685 passed, 3 skipped in 870.84s (0:14:30)
```

Exit 0. Failures: **none**.

### Opening-depth timeout

**Did not fail** on this isolated run (`CARGO_TARGET_DIR` unset). Previously reported opening depth-2 cap timeout is **not** present in this full-suite result. Cargo smoke and hook-CATS native pack also passed (0 failed).

## Isolated `.pyd` confirmation

`scrabble_native.__file__` is under the isolated_site, not `.venv`. The `.venv` `.pyd` was not copied or overwritten.
