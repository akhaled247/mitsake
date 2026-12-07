---
title: Scan-line start-reach candidate snapshot; validate-only FAIL on pdb
audience: agent
agent_load: default
---

# 2026-12-06 scan-line candidate snapshot — STOP

Delegated Cursor agent. No Rust/Python source edits. No paired games. No seed reserve/consume. No TASK.md / benchmark-seeds.md edits. No commit/reset.

## Commands

1. `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --snapshot-candidate ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-candidate.zip` — exit **0**
2. `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-baseline.zip --candidate-bundle ai-vault-scrabble\AI_Vault\experiments\BENCH-scan-line-start-reach-candidate.zip --base-seed 20298355 --games 40 --validate-only` — exit **1**

Validate-only stderr: `non-native files differ ... ['scrabble_native/scrabble_native.pdb']`. Seed lifecycle not reached (`20298355` still unregistered).

## Artifacts / hashes (SHA-256)

| Object | Hash |
| --- | --- |
| Baseline zip | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (1787406 B) |
| Candidate zip | `ba3f778d4216e1a6205ac2e8f4f39dff1440fd3b17a701d4630b048aed5f1804` (1783060 B) |
| Baseline `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` ABI `cp313-win_amd64` |
| Candidate `.pyd` | `d6e76b65d963f3f1f63cdbebd901af7ba622024c8c5818e371176f4300fe74dc` ABI `cp313-win_amd64` |
| Baseline pdb | `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` |
| Candidate pdb | `f7619b9b64b2cf3551af076f75e5a6e810fc530774f2b2cd1327b3b451143537` |
| Baseline source-tree digest | `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4` |
| Candidate source-tree digest | `ebf5cfed9e7eb784a148e4cc80afadcd3a3f163b23cd930563b946928abc9c7f` |
| Baseline `movegen.rs` | `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` size 112907 |
| Candidate `movegen.rs` | `909e778ff95efec05b7b0cfe6d2fb1c48d2c55dfc48f2aa691869359285734e8` size 122548 |
| `search.rs` (both) | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` |
| HEAD | `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |

Sidecar: `BENCH-scan-line-start-reach-candidate.manifest.json` (outer; 21 `native_source_inputs`).

## Source / zip delta

- Native compile inputs: **only** `scrabble_native/src/movegen.rs` hash/size changed (21 keys equal otherwise).
- Zip members (149): **two** differ — `.pyd` (expected) and `.pdb` (tooling treats pdb as non-native → validate FAIL). Python/`__init__.py` members identical.

STOP: pair is not native-only under current helper. Do not reserve `20298355` or run games until pdb identity is resolved without editing engine source.
