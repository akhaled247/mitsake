---
title: stack-score-spans candidate snapshot; PDB substituted; seeds uninvoked
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans candidate freeze

No Rust/Python engine source edits. No paired games. No root `benchmark.py` run. No seed consume. No `docs/plan/benchmark-seeds.md` edits. No commit/reset.

Porcelain redaction original token **20298475** lives **only** here and in the markdown prereg filename (not in experiment JSON). The untracked preregistration filename contains that token and is not a match invocation. Supplemental token **20298515** was **not** present in raw `status_porcelain`; it is recorded here only.

Working-tree lifecycle table still has **no** rows for **20298475** / **20298515**. This session did not add, remove, or invoke them.

## Commands (this session)

1. `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --snapshot-candidate ai-vault-scrabble\AI_Vault\experiments\BENCH-stack-score-spans-candidate.zip` — exit **0**
2. Artifact-only copy of baseline ZIP member `scrabble_native/scrabble_native.pdb` into the candidate ZIP; candidate `.pyd` preserved.
3. Bundle compare via imported `validate_engine_bundle` + `require_native_only_bundle_delta` (no `--base-seed`, no ledger write) — both validations succeeded; native-only delta clean.

CLI `--validate-only` still requires `--base-seed`/`--games` and would hit `_require_fresh_block`. That path was **not** used.

## Hashes (SHA-256)

| Object | Hash |
| --- | --- |
| Baseline zip (unchanged) | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (1787406 B) |
| Candidate zip (after PDB copy) | `9b2cf028d086ea12c1519dd2800ac5410955579eb2363d97d054ce441c0d06c3` (1786765 B) |
| Prior candidate zip (pre-PDB copy) | `1503adbaee662dd15704065c247bc92bbecf765a0aead6ae165d3057417efa6c` |
| Baseline `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` ABI `cp313-win_amd64` |
| Candidate `.pyd` (unchanged by PDB copy) | `5f6e2c6d7c046173c2feb61da81dd45fd9d95d9ab29662bde80552a6c5750d95` ABI `cp313-win_amd64` |
| Baseline / substituted pdb | `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` |
| Replaced candidate pdb | `2db1caa808b76e7965906167d90a338130802d52fce978455873bd22a574cb17` |
| Baseline source-tree digest | `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4` |
| Candidate source-tree digest | `ae5796c81e2d1f0b93d3b07251156b71b922ddd3c0368d56902858fd3080e6a9` |
| Baseline `score.rs` | `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` size 12794 |
| Candidate `score.rs` | `fcb7d49ad19bcde39defa12b0f59d86d10ef80dd6b332c0a07643c28fdaeb9fd` size 20017 |
| `movegen.rs` (both) | `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` size 112907 |
| `search.rs` (both) | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` size 476990 |
| Sidecar `patch_sha256` | `2ee1a12fe1ddce41e3ea82142024e298ce842fd71f3413306d3bdcc7b6e665ba` |
| HEAD | `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |

Sidecar: `BENCH-stack-score-spans-candidate.manifest.json` (outer; 21 `native_source_inputs`; `status_porcelain_normalization`; `debug_pdb_substitution`). Experiment JSON does not contain `20298475` or `20298515`.

## Source / zip delta

- Native compile inputs: **only** `scrabble_native/src/score.rs` hash/size changed (21 keys equal otherwise).
- Zip members (149): after PDB substitution, **one** member differs — the `.pyd`. 148 non-native members byte-identical.
- Imported delta: `changed_source_inputs=["scrabble_native/src/score.rs"]`; `source_attribution=recorded`; `abi_identical=true`.

## Test evidence cited (not re-run this session)

- Prior focused Rust: `cargo test --lib score::` → **7 passed** (checkpoint `2026-12-06-stack-score-spans-implemented-focused-tests.md`).
- This freeze did **not** re-run full `cargo test` or full Mitsake pytest and did **not** run games.

## Files touched

- `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-candidate.zip`
- `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-candidate.manifest.json`
- `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-2026-12-06-20298475-preregistration.md` (hashes; gates table unchanged)
- `TASK.md` (freeze hashes; ledger untouched)
- `RESEARCH_LOG.md` (SNAPSHOT / no match row)
- this checkpoint; `AGENT_CURRENT.md` pointer
