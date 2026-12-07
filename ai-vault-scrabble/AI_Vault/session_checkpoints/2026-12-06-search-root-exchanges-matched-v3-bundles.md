---
title: Search-root-exchanges source-matched v3 bundles and prereg amendment
audience: agent
agent_load: default
date: 2026-12-06
prior_checkpoint: session_checkpoints/2026-12-06-search-root-exchanges-matched-bundles.md
---

# Search-root-exchanges matched v3 bundles (no invocation)

Pre-measurement amendment. No official seed, match, benchmark arm, commit, reset, or main-tree engine source edit. Seeds **20298895–20298934** and **20298935–20298974** remain **RESERVED_NOT_INVOKED**. Next unused **20298975**. Decision thresholds unchanged.

## Why (no outcome data)

v1 clean hybrid is invalid diagnostics: full pytest **1630 passed / 4 failed / 1 skipped**.

v2 matched is invalid. Exact reason: **both v2 natives omitted pre-reply root refill from `parallel_legacy_trial_value`**. Candidate **1616 passed / 18 failed / 1 skipped**. Rebuilt play-only baseline had the **same 18 M795 failures**. Frozen fused KEEP `.pyd` **passed those 18 M795 tests**.

Correct shared default behavior is now in **both v3 arms**: mode-0 root refill order, union pretrial deadline fallback/telemetry, M795 parallel fixed-world refill.

## Worktrees (unchanged paths; not rebuilt this session)

- Candidate: `C:\Users\abdul\AppData\Local\Temp\scrabble-search-root-exchanges-clean-20261206-175116` at `e72ac1e0`
- Baseline: `C:\Users\abdul\AppData\Local\Temp\scrabble-sre-matched-baseline-20261206` at `e72ac1e0`
- Current Python package 146 files byte-identical across those roots (`python mismatches=0`).
- Native compile sources differ only `scrabble_native/src/lib.rs` and `src/search.rs` (exchange implementation/ABI/tests on candidate). No profiler wrappers. `movegen.rs` identical. Both `parallel_legacy_trial_value` bodies include ply-1 root refill after opponent draw.

## Verified release pyds

Directory `C:\Users\abdul\AppData\Local\Temp\scrabble-sre-m795-port-20261206-1907`:

| Arm | Path | SHA-256 | bytes |
| --- | --- | --- | --- |
| baseline | `baseline-pyd\extract\scrabble_native\scrabble_native.cp313-win_amd64.pyd` | `76b1b37306858b43129bdb8cb36edddee7e976937c56ce6030bed332636779b8` | 2871808 |
| candidate | `candidate-pyd\extract\scrabble_native\scrabble_native.cp313-win_amd64.pyd` | `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046` | 3020800 |

Per-build PDBs differed (`b88dca6e…` vs `267f169f…`) and were **not** packaged. Both zips reuse one identical PDB from v2 matched-baseline member `scrabble_native/scrabble_native.pdb` SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` (1937408 B).

## Bundles (new names; v1/v2 preserved)

| Bundle | Zip SHA-256 | pyd SHA-256 | source digest |
| --- | --- | --- | --- |
| `BENCH-search-root-exchanges-matched-v3-baseline.zip` | `0e20efca8f5a807df95118fb92ef94c7632f589a9006b5aed6ec34eb34688871` | `76b1b37306858b43129bdb8cb36edddee7e976937c56ce6030bed332636779b8` | `e2474b6ad38f04bcced814a250c1ed460f5d39c0e18cf0008a5c82c5398e4385` |
| `BENCH-search-root-exchanges-matched-v3-candidate.zip` | `c21443e6072ef73e046f7c809acec027515c5beb8216f784b11af5786af2503e` | `d9a0bc4b97eb94f3b549e97157eaef72839033c6da79ae1fce41272850d82046` | `030bda607cd0c63af6783154ba0b8899ff72b23f48ceb9c7731cd1bee2eb143d` |

Created with `snapshot_current_engine_bundle` (`engine_root` = worktree `mitsake/`; `native_package_dir` = staged wheel native dirs with shared PDB). `validate_engine_bundle` + `require_native_only_bundle_delta`: Python 146 files; 148 non-native members identical; native bytes differ; `changed_source_inputs=["scrabble_native/src/lib.rs","scrabble_native/src/search.rs"]`; `source_attribution=recorded`.

Preserved v1/v2 zip SHA-256 prefixes: clean-baseline `c32519fc…`, clean-candidate `9b3820ee…`, matched-baseline `7ff9fb10…`, matched-candidate `4e23147d…`.

## Focused v3 pyd checks (not re-run this session; no full gate)

- Baseline: 18 M795 + 5 parity/telemetry pass.
- Candidate: 18 M795 + 5 parity/telemetry + 8 exchange tests pass.

**Superseded:** exact v3 cargo/pytest later **passed** (143/4 ignored; 1634 passed / 1 skipped). See `session_checkpoints/2026-12-06-search-root-exchanges-v3-gates.md`. This file remains the v3 bundle-construction record.

## Validate-only (read-only)

`mitsake/.venv/Scripts/python.exe benchmarks/paired_engine_benchmark.py --baseline-bundle …/BENCH-search-root-exchanges-matched-v3-baseline.zip --candidate-bundle …/BENCH-search-root-exchanges-matched-v3-candidate.zip --base-seed 20298895 --games 40 --candidate-search-root-exchanges --validate-only`

Exit **0**. JSON `ok=true`, `validate_only=true`, `same_seed_pairing=true`, game seeds `20298895`–`20298934` (40). Did not mark seeds. Ledger rows still `RESERVED_NOT_INVOKED`. Next unused **20298975**.

## Main worktree

HEAD `e72ac1e0`. Installed venv `.pyd` unchanged `a7950ac75ed617429bfde5f2fc11869a84934c834fb844d52e16ea8931fbceb6`. No edits to main engine source/native extension this session.

## Next

Official paired invocation on reserved **20298895** with v3 zips (gates already recorded). Do not use v1/v2. Keep/revert thresholds unchanged. No strength claims.
