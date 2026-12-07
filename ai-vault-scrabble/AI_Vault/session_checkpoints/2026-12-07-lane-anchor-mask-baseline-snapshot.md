---
title: Lane-anchor-mask artifact-only baseline snapshot
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 lane-anchor-mask baseline ZIP

Retry after `worktree_identity` became byte-safe. Artifact-only. No tests, games, seeds, or source edits. Seed `20299015` unreserved.

## Command

```
C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe C:\GitHub\scrabble\benchmarks\paired_engine_benchmark.py --snapshot-candidate C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\BENCH-lane-anchor-mask-baseline.zip
```

Exit 0. `--snapshot-candidate` returns before any seed/arm path.

## Artifacts

| Path | SHA-256 | bytes |
| --- | --- | --- |
| `ai-vault-scrabble/AI_Vault/experiments/BENCH-lane-anchor-mask-baseline.zip` | `4fe1e679b552caea30e6da152b49066cca356337bd4b5d45f4776f2b94e18a06` | 1805887 |
| sidecar `…/BENCH-lane-anchor-mask-baseline.manifest.json` | `67bb770b7fbd8ffcb5e4ae1c9b3462f05a31617a3a10068b2a6aa42634ed5bd5` | 60265 |

Manifest `bundle_zip_sha256` matches ZIP. 149 members; sidecar not inside ZIP. All member SHA-256 match sidecar `files`. No `.rs` / lexicon / venv members.

## Native identity

- Arcname `scrabble_native/scrabble_native.cp313-win_amd64.pyd`
- ABI `cp313-win_amd64`; `soabi`/`ext_suffix`/`platform` match live CPython 3.13 win-amd64
- `.pyd` SHA-256 `4875ef4f22196173e82f2442ab6a3d267a2e1e401241c0a65853c639f90b0b26` (2933760) equals live `mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd`
- PDB `53de4721d893221603ba0653130662f6c8831d9c81614d2a811920f0caedcf23` (1953792)
- `scrabble_native/__init__.py` `b9fe3702d508f4551ff983392c5d74e5e56395e80146a298f8a1a149d9f2038b`
- `max_play_score_profiled` absent (`hasattr` false; bytes `-1`). `best_play_profiled` present. Cargo `maxscore-profile` is opt-in, not default.
- Python `native_max_play_score_profiled` still exists in bundled `native_bridge.py` and raises if the native symbol is missing.

## Source digest (hashed, not copied)

`native_source_tree_digest` `72e3dfbbb39a23d5a206f61ef40c1cb095a0fc1151d6241ef7ad723b05016e2e` (21 inputs). `native_source_copied_into_bundle=false`. No hashed native compile input is newer than the installed `.pyd` (mtime only).

HEAD `e72ac1e086de7fa65fa07970a771132f2d348253`. `patch_sha256` `55a91e313c2b93eae84b008caaa8c809082a6b46df83b0eb5bc02b8709cd4611`. Identity confidence: snapshot of currently tested package/native; not a match arm. `exact_four_game_arm_claimed=false`.

## Later candidate member-delta (not built)

`require_native_only_bundle_delta` allows only the declared `.pyd`/`.so` to differ. Expected: 146 Python members identical; `scrabble_native/__init__.py` identical; **PDB must stay identical** or the helper fails (PDB is non-native). Compile-input delta for the planned mask: exactly `scrabble_native/src/movegen.rs`.

## Caveats

- Sidecar `status_porcelain` includes these new untracked ZIP/manifest names; `git diff HEAD` does not hash untracked ZIP bytes.
- Dirty worktree preserved. No seed ledger / default / champion change. Not keep/revert court. Not identity-proven vs `20298311` four-game arm.
