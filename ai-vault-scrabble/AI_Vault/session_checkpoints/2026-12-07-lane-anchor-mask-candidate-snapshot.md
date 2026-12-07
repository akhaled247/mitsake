---
title: Lane-anchor-mask artifact-only candidate snapshot
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 lane-anchor-mask candidate ZIP

Artifact-only. No tests, games, paired arms, source/docs/tests/seed-ledger edits. Seed `20299015` unreserved. Installed candidate `.pyd` left in place.

## Commands

```
C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe C:\GitHub\scrabble\benchmarks\paired_engine_benchmark.py --snapshot-candidate C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\BENCH-lane-anchor-mask-candidate.zip
```

Exit 0. `--snapshot-candidate` returns before any seed/arm path. `--validate-only` was **not** used (it requires `--base-seed`/`--games`).

Then imported `validate_engine_bundle` + `require_native_only_bundle_delta` from `benchmarks/paired_engine_benchmark.py` against frozen baseline `BENCH-lane-anchor-mask-baseline.zip`. Native-only delta **PASS**.

## PDB substitution

Maturin PDB differed. Copied baseline zip member `scrabble_native/scrabble_native.pdb` into the candidate zip only. Installed venv PDB/`.pyd` were not rewritten.

| Object | SHA-256 | bytes |
| --- | --- | --- |
| Candidate zip after snapshot (pre-PDB copy) | `30e2f027fff0ce764fab4aeb294dd131c8ed17a4adfb24dca99a95df3d164ce5` | 1805409 |
| Candidate zip after PDB copy (final) | `c66d166ee7c891cc865824496a09c3e840f309a82be710012a3e10e95ef6361c` | 1805448 |
| Sidecar `BENCH-lane-anchor-mask-candidate.manifest.json` | `19760f6f7b4c17e836844454437a57f36b26f8dd4c477c11bcf68f1ba8411917` | 61720 |
| Baseline zip (unchanged) | `4fe1e679b552caea30e6da152b49066cca356337bd4b5d45f4776f2b94e18a06` | 1805887 |
| Baseline `.pyd` | `4875ef4f22196173e82f2442ab6a3d267a2e1e401241c0a65853c639f90b0b26` | 2933760 |
| Candidate `.pyd` (live + zip) | `6223f712a3d3589aa1d7a0fb6ab9bdf62da15caad118844327aa5ad7d1a13562` | 2931200 |
| Baseline / substituted PDB | `53de4721d893221603ba0653130662f6c8831d9c81614d2a811920f0caedcf23` | 1953792 |
| Replaced candidate PDB (zip only) | `d476577c779f738ce1cd593ca41554ea1ba27f5a1e32aa97e3c439ac60a69b46` | 1953792 |

## Native / ABI / profile

- Arcname `scrabble_native/scrabble_native.cp313-win_amd64.pyd`
- ABI `cp313-win_amd64`; `soabi`/`ext_suffix`/`platform` match live CPython 3.13 win-amd64
- `max_play_score_profiled` absent (`hasattr` false). `best_play_profiled` present.
- `scrabble_native/__init__.py` identical `b9fe3702d508f4551ff983392c5d74e5e56395e80146a298f8a1a149d9f2038b`
- Live installed `.pyd` SHA matches candidate zip member after PDB rewrite.

## Member delta (149 members)

After PDB copy: **only** `scrabble_native/scrabble_native.cp313-win_amd64.pyd` differs. `compared_non_native_file_count` **148** identical. Sidecar not inside ZIP.

## Source digest (hashed, not copied)

`changed_source_inputs=["scrabble_native/src/movegen.rs"]` (21 keys). `source_attribution=recorded`.

| Input | SHA-256 | size |
| --- | --- | --- |
| Baseline `movegen.rs` | `2399700214c34a8ce864e7594b16ad0324101daa4b8befcdca84230ed699d53a` | 175556 |
| Candidate `movegen.rs` | `87fdb56a27551b38becccaa15b6b96c337477455cb74239a3d5e3ee48e3f5573` | 182815 |
| Baseline `native_source_tree_digest` | `72e3dfbbb39a23d5a206f61ef40c1cb095a0fc1151d6241ef7ad723b05016e2e` | |
| Candidate `native_source_tree_digest` | `63ef34d0d5fcb5536431eee2fd2e3bf56442febea0159ee9ea6ddbd4ee1db1f9` | |

HEAD `e72ac1e086de7fa65fa07970a771132f2d348253`. Candidate sidecar `patch_sha256` `18f115b5ecba0b8d723b1874dc75ca540ba1bdcd3d99afdca1b21fa8db9b2683`. Identity: snapshot of currently tested package/native; not a match arm. `exact_four_game_arm_claimed=false`.

## Caveats

- Dirty worktree preserved. No seed ledger / default / champion change. Not keep/revert court. Not identity-proven vs `20298311` four-game arm.
- Next: preregistration, then reserve `20299015` only after both bundles and prereg are reviewed.
