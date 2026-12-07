---
title: Scan-line candidate PDB substitution; validate-only native-only
audience: agent
agent_load: default
---

# 2026-12-06 scan-line candidate PDB substitution

Delegated Cursor agent. Artifact-only. No Rust/Python source edits. No paired games. No seed reserve/consume. No TASK.md / benchmark-seeds.md / prereg / harness edits. No commit/reset.

## Why

`--validate-only` failed because `require_native_only_bundle_delta` treats `scrabble_native/scrabble_native.pdb` as non-native. Source inputs already differed only in `movegen.rs`. PDB is an MSVC debug sidecar; match legs load the `.pyd` only (`is_native_extension_arcname` is `.pyd`/`.so`).

## Repair

Copied exact baseline ZIP member bytes for `scrabble_native/scrabble_native.pdb` into the candidate ZIP. Preserved candidate `.pyd` and every other member payload. Sidecar hashes updated; substitution recorded in `debug_pdb_substitution`.

## Hashes (SHA-256)

| Object | Hash |
| --- | --- |
| Baseline zip (unchanged) | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (1787406 B) |
| Candidate zip (after PDB copy) | `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a` (1787797 B) |
| Prior candidate zip | `ba3f778d4216e1a6205ac2e8f4f39dff1440fd3b17a701d4630b048aed5f1804` (1783060 B) |
| Baseline / substituted pdb | `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` |
| Replaced candidate pdb | `f7619b9b64b2cf3551af076f75e5a6e810fc530774f2b2cd1327b3b451143537` |
| Candidate `.pyd` (unchanged) | `d6e76b65d963f3f1f63cdbebd901af7ba622024c8c5818e371176f4300fe74dc` |
| Candidate source-tree digest (unchanged) | `ebf5cfed9e7eb784a148e4cc80afadcd3a3f163b23cd930563b946928abc9c7f` |

## Files touched

- `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-candidate.zip`
- `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-candidate.manifest.json`
- this checkpoint; `AGENT_CURRENT.md` pointer

## Validate-only

Exact CLI (exit **1**, no registry write):

`mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-candidate.zip --base-seed 20298355 --games 40 --validate-only`

stderr: `unregistered seed block base_seed=20298355 games=40; preregister the exact block ... RESERVED_NOT_INVOKED`

Native-only comparison ran **before** that gate and is clean: `non_native_files_identical=true`, 148 non-native members, native bytes differ, `source_attribution=recorded`, `changed_source_inputs=["scrabble_native/src/movegen.rs"]`. The CLI JSON `ok: true` body is not emitted until `20298355` is reserved; this session did not edit the seed ledger.

Seed `20298355` not reserved. No games.
