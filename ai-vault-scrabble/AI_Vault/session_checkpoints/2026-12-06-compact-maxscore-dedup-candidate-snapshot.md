---
title: compact-maxscore-dedup candidate snapshot; PDB substituted; dual seeds unreserved; supplemental root prereg
audience: agent
agent_load: default
---

# 2026-12-06 compact-maxscore-dedup candidate freeze

No Rust/Python engine source edits. No paired games. No root `benchmark.py` run. No seed reserve/consume. No `docs/plan/benchmark-seeds.md` edits. No RESEARCH_LOG outcome rows. No benchmark JSON. No commit/reset.

Porcelain redaction original token **20298395** lives **only** here (not in experiment JSON). The untracked preregistration filename contains that token and is not a match invocation. Supplemental root token **20298435** is recorded in the prereg markdown and this checkpoint only (not in experiment JSON).

Prereg amendment (this session, before any results): paired keep/revert gates **unchanged**. Added **supplemental, descriptive-only** literal root command `python3 benchmarks/benchmark.py --base-seed 20298435 --games 40` (Windows may use `mitsake/.venv/Scripts/python.exe` for the same script). Paired block **20298395–20298434**. Supplemental block **20298435–20298474**. Both **unreserved**, **distinct**, and **must both** be reserved before **either** run. Supplemental metrics are standalone `Moves/Sec` and heuristic `score_rate` / mean spread; **not** comparative to the pinned baseline; **not** Macondo; **not** promotion; **not** a paired-gate substitute. Both ranges are **fresh** vs consumed `20298311`–`20298394`.

## Commands (this session)

1. `mitsake\.venv\Scripts\python.exe benchmarks\paired_engine_benchmark.py --snapshot-candidate ai-vault-scrabble\AI_Vault\experiments\BENCH-compact-maxscore-dedup-candidate.zip` — exit **0**
2. Artifact-only copy of baseline ZIP member `scrabble_native/scrabble_native.pdb` into the candidate ZIP; candidate `.pyd` preserved.
3. Bundle compare via imported `validate_engine_bundle` + `require_native_only_bundle_delta` (no `--base-seed`, no ledger write) — both validations succeeded; native-only delta clean.

CLI `--validate-only` still requires `--base-seed`/`--games` and would hit `_require_fresh_block`. That path was **not** used so `20298395` stays unregistered.

## Hashes (SHA-256)

| Object | Hash |
| --- | --- |
| Baseline zip (unchanged) | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (1787406 B) |
| Candidate zip (after PDB copy) | `9e861eba04752429e90e1b462ba37997e3f6a2ec8ac7a65d4e6ead6b7b42f950` (1787308 B) |
| Prior candidate zip (pre-PDB copy) | `d1f1317bf13b9c2764d426d92cf7d9131953dbf10fb6a7fd60d61c4167a3a288` |
| Baseline `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` ABI `cp313-win_amd64` |
| Candidate `.pyd` (unchanged by PDB copy) | `b6317c69f865b00e98602a532ddd6c932c28dd63d4204c0c4d9f1cc25700a71b` ABI `cp313-win_amd64` |
| Baseline / substituted pdb | `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` |
| Replaced candidate pdb | `b5bd42ec7a3b9b73ace894dfb99eb2952551279cf96fe453970cbd63a2d1bd9f` |
| Baseline source-tree digest | `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4` |
| Candidate source-tree digest | `cdc64851c0907731e5bbefbae47d5b008b8a0edb51bb45d7e17acf94bf6db847` |
| Baseline `movegen.rs` | `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` size 112907 |
| Candidate `movegen.rs` | `cc7caf0af1713aa5cdf03d660a345721cdf1fd0b63d2e7c0709cf4e42698ade8` size 119490 |
| `search.rs` (both) | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` size 476990 |
| HEAD | `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |

Sidecar: `BENCH-compact-maxscore-dedup-candidate.manifest.json` (outer; 21 `native_source_inputs`; `status_porcelain_normalization`; `debug_pdb_substitution`). Experiment JSON does not contain `20298395`.

## Source / zip delta

- Native compile inputs: **only** `scrabble_native/src/movegen.rs` hash/size changed (21 keys equal otherwise).
- Zip members (149): after PDB substitution, **one** member differs — the `.pyd`. 148 non-native members byte-identical.

## Test evidence cited (not re-run this session)

- Focused Rust after the `compact_seen` field merge: `cargo test --lib compact_` with `PYO3_PYTHON=mitsake/.venv` and `PYTHONHOME=sys.base_prefix` → **4 passed**, 0 failed, 135 filtered, wall 25.41 s (session `f7d2e702`).
- This freeze did **not** re-run full `cargo test --lib` or full Mitsake pytest and did **not** run games.

## Files touched

- `ai-vault-scrabble/AI_Vault/experiments/BENCH-compact-maxscore-dedup-candidate.zip`
- `ai-vault-scrabble/AI_Vault/experiments/BENCH-compact-maxscore-dedup-candidate.manifest.json`
- `ai-vault-scrabble/AI_Vault/experiments/BENCH-compact-maxscore-dedup-2026-12-06-20298395-preregistration.md` (hashes; gates table unchanged; supplemental root `benchmark.py` registered as descriptive-only)
- `TASK.md` (cycle status + dual unreserved blocks; ledger untouched)
- this checkpoint; `AGENT_CURRENT.md` pointer
