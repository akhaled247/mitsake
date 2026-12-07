# Engine snapshot for root-harness baseline 20298311

**Identity:** current tested correctness-gate snapshot; baseline match identity unproven.

This is **not** claimed as the exact four-game arm (`20298311`–`20298314`).

## Bundle

| Item | Path |
| --- | --- |
| Zip (read-only) | `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.zip` |
| Sidecar manifest | `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.manifest.json` |
| Inner manifest | `MANIFEST.json` inside the zip |
| Metrics JSON (link only) | `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311.json` |

Zip SHA256: `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc` (1,356,109 bytes). Native `.pyd` SHA256: `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3`.

Contents: `scrabble_engine/` Python package (146 files) plus `scrabble_native/__init__.py` and `scrabble_native.cp313-win_amd64.pyd`. Per-file SHA256 is in the manifest.

## Limits

- Whole-tree `patch_sha256` from the baseline JSON does **not** match the current worktree (later harness/docs/tests/vault dirty files).
- Baseline JSON has no per-file engine hashes, so bitwise identity with the four-game run is unproven.
- HEAD matches `d4f07ba4e522b980c80b48cebc75adea2bdd1149`. No `scrabble_engine` or `search.rs` mtime is after the baseline artifact (`2026-12-06 01:46:32`). Native extension mtime `2026-12-06 01:14:04` is before that artifact.
- Lexicon is **hash-only** (`nwl23`, SHA256 `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`). Not copied.
- No venv, secrets, PDB, or game-outcome tables.
- Native ABI: CPython 3.13 Windows amd64 (`cp313-cp313-win_amd64`). Not portable to other ABIs.
- Not a champion default. Not promotion. Not a performance improvement.

Later A/B runners may use this zip as an immutable control arm **only** under the identity label above.

## Extract check (this session)

Temp extract: 149 zip entries; 148 payload hashes matched the sidecar; `importlib` resolved `scrabble_engine` and `scrabble_native` to the extract package directories. No match and no full suite were run.
