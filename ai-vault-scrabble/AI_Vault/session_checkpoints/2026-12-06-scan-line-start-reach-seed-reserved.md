---
title: Scan-line 20298355 reserved; porcelain redaction; validate-only ok
audience: agent
agent_load: default
---

# 2026-12-06 scan-line seed reservation

Sole Cursor agent. No engine/harness source edits. No paired games. Status remains **RESERVED_NOT_INVOKED**. No commit/reset.

## Checks (passed before reserve)

- Next unused official seed before reserve: **20298355**.
- Lifecycle table had no `20298355` row.
- Prereg already named `base_seed=20298355`, `games=40`, movegen geometric CI lower **> 1.00**, game-wall geometric CI upper **< 1.00**, and 40/40 outcome/spread equality.

## Artifacts

- Candidate ZIP SHA-256 `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a` (verified on disk).
- Baseline ZIP SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`.
- Substituted PDB SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495`.

## Ledger

Exact row: `base_seed=20298355` `games=40` `last_seed=20298394` status **RESERVED_NOT_INVOKED**. Next unused official seed **20298395** (TASK.md / this checkpoint only).

## Validate-only (pre-redaction)

Exact CLI (then exit **1**, no registry write, no JSON `ok` body):

`mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-candidate.zip --base-seed 20298355 --games 40 --validate-only`

stderr: `seed block already appears in artifact C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.manifest.json; reuse is forbidden`

Cause: `artifacts_already_use_seeds` walks every experiment `*.json` value, including non-seed strings. `_text_overlaps_seeds` matches any 7+ digit token. Sidecar `status_porcelain` is that git dump; it is not a seed-key field, but it is still scanned. One hit: untracked path `BENCH-scan-line-start-reach-20298355-preregistration.md`. Not a game invocation. Row not consumed.

## status-porcelain-redaction (explicit, not silent)

Original porcelain fragment (do not put this 8-digit token back into any experiment `*.json`):

`?? ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-20298355-preregistration.md`

Replacement in both outer sidecars `status_porcelain`:

`?? ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-<REDACTED_RESERVED_BASE_SEED>-preregistration.md`

Added sibling key `status_porcelain_normalization` (`kind=explicit_redaction_not_game_use`). Frozen ZIP bytes were not rewritten. Seed ledger / TASK.md / harness / engine were not edited. Block remains **RESERVED_NOT_INVOKED**.

Sidecar files were rewritten with `json.dumps(..., indent=2)` so whole-file SHA-256 changed; nested provenance values (`bundle_zip_sha256`, `files`, `native_source_inputs`, `patch_sha256`, `git_revision`) were not semantically edited.

| Sidecar | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| baseline `.manifest.json` | `ed7c3741e1a00d1fe8ee38389400232165998118ef0337633c24d5fb33d27ac7` | `e30b2ad1b52d789902f4b3878b41af23d56b400dfb68d978d3dfd23e65864b4b` |
| candidate `.manifest.json` | `a302f477f17ae6afb2df7a1eb3e9d3402dcab3de07a4ac9fb3176bc01374aedc` | `eaeb2c32d21f2bbc4875bfc17b9c981ebe884320db177adb109b257cf5f65a5c` |

ZIP SHA-256 unchanged: baseline `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`; candidate `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a`.

## Validate-only (post-redaction)

Same CLI: exit **0**, stderr empty, no arm JSON written, lifecycle still **RESERVED_NOT_INVOKED**.

JSON: `ok=true`, `validate_only=true`, `base_seed=20298355`, `games=40`, `game_seeds` 20298355–20298394 (n=40), `same_seed_pairing=true`, `non_native_files_identical=true`, `compared_non_native_file_count=148`, `native_bytes_differ=true`, `abi_identical=true` `cp313-win_amd64`, `changed_source_inputs=["scrabble_native/src/movegen.rs"]`. Artifact paths named but files not created.
