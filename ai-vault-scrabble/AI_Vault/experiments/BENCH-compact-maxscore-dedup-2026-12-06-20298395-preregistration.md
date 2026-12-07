---
title: Paired native pre-screen preregistration — compact-maxscore-dedup
audience: agent
agent_load: optional
date: 2026-12-06
candidate: compact-maxscore-dedup
proposed_base_seed: 20298395
proposed_games: 40
supplemental_root_base_seed: 20298435
supplemental_root_games: 40
reservation: consumed_fail_reverted
---

# Paired native pre-screen: compact max-score placement dedup

**Status:** **FAIL / REVERTED**. Paired block **20298395–20298434** **CONSUMED**. Supplemental root block **20298435–20298474** **CONSUMED**. Keep/revert gates in the table below were **unchanged** after seeing results. Exact failed check: game-wall geometric CI **upper bound is not < 1.00** (CI includes 1). Throughput CI **did** pass. Do **not** misstate wall as a measured regression. Restored only `mitsake/scrabble_native/src/movegen.rs` from HEAD.

Candidate name: **compact-maxscore-dedup**.

## Question and hypothesis

On `generate_plays_max_score` only, can `scan_line`'s terminal `record` path replace the sorted `Vec<(usize, usize, u8, bool)>` / `HashSet<Vec<...>>` identity with the existing packed `u128` placement key in a `HashSet<u128>`, raising legal-play throughput and lowering paired game wall time without changing results?

Current default (max-score) record path in `mitsake/scrabble_native/src/movegen.rs` (`scan_line` closure `record`, after bingo-pattern and softmax early returns): copies `placed` to a heap `Vec`, `sort_by` on `(row, col, letter, blank)`, then `HashSet::contains` / `insert` before `placement_score_total`. `generate_plays_max_score` and `generate_plays_max_score_with_context` construct `ScanAcc` with `track_best=false`, `track_all=false`, `track_equity=false`, `track_softmax=false`, `softmax_compact_dedup=false`, so they take that default branch.

The packed key already exists as `compact_placement_key` and is used when `softmax_compact_dedup` is true (softmax / M-329 path). This candidate enables that identity **only** for the max-score terminal branch. Do **not** alter trie `walk`, start-loop, `covers`, scoring (`placement_score_total`), move/play order of other generators, or other `record` modes (`track_bingo_patterns`, `track_softmax`, `topk_by_score`, `track_equity`, `track_best`, `track_all`).

## Source provenance

Appel and Jacobson describe anchor-based move generation that emits each across play once (unique leftmost newly covered square / left-part bound). See *The World's Fastest Scrabble Program*, Communications of the ACM 31(5), 1988, section 3.3 / 3.3.1, [author-hosted PDF](https://users.cs.northwestern.edu/~robby/uc-courses/22001-2008-winter/worlds-fastest-scrabble-appel-jacobson.pdf). No code is copied. **This candidate does not claim their algorithm** and does not change uniqueness of generation; it only reduces this engine's duplicate-terminal **identity** cost when the current walker still records the same placement more than once.

Local encoding and prior diagnostic: `compact_placement_key` in `movegen.rs` (count in bits 98+, seven sorted 14-bit cell/letter/blank fields). Domain stated in `M-329_compact-move-deduplication_preregistration.md`: board cells 0–224, letters 0–26, at most seven newly placed tiles (`RACK_SIZE = 7` in `scrabble_native/src/rules.rs`). Function uses `placed.len().min(7)`. Existing unit test `compact_keys_are_order_independent_and_distinguish_legal_fields` checks order independence and a few field distinctions; it is **not** an exhaustive collision search. M-329 applied this key to streaming softmax only (exact counts/probabilities; speedup below that experiment's gate) and is **not** transferable evidence for this max-score screen.

## Frozen comparison

- Baseline ZIP (reuse, do not rebuild for this prereg): `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-baseline.zip`, SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (re-hashed this session; size 1787406). Sidecar `BENCH-scan-line-start-reach-baseline.manifest.json`.
- Baseline native `.pyd`: SHA-256 `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`, ABI `cp313-win_amd64`.
- Baseline source-input tree digest: `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`. `movegen.rs` SHA-256 `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` (working tree equals HEAD blob; matches freeze sidecar). Dirty `search.rs` SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` (unchanged vs freeze sidecar; **not** this cycle's delta).
- Candidate ZIP: `ai-vault-scrabble/AI_Vault/experiments/BENCH-compact-maxscore-dedup-candidate.zip`, SHA-256 `9e861eba04752429e90e1b462ba37997e3f6a2ec8ac7a65d4e6ead6b7b42f950` (1787308 B). Outer sidecar `BENCH-compact-maxscore-dedup-candidate.manifest.json`.
- Candidate native `.pyd`: SHA-256 `b6317c69f865b00e98602a532ddd6c932c28dd63d4204c0c4d9f1cc25700a71b`, ABI `cp313-win_amd64` (arcname `scrabble_native/scrabble_native.cp313-win_amd64.pyd`).
- Candidate source-input tree digest: `cdc64851c0907731e5bbefbae47d5b008b8a0edb51bb45d7e17acf94bf6db847`. Sole compile-input change vs freeze: `scrabble_native/src/movegen.rs` SHA-256 `cc7caf0af1713aa5cdf03d660a345721cdf1fd0b63d2e7c0709cf4e42698ade8` (size 119490). Dirty `search.rs` SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` (size 476990; equal freeze sidecar).
- Baseline-PDB substitution (debug sidecar only; match legs load the `.pyd`): candidate ZIP member `scrabble_native/scrabble_native.pdb` was replaced with the exact baseline ZIP member bytes. Substituted PDB SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` (same as baseline). Replaced candidate PDB SHA-256 `b5bd42ec7a3b9b73ace894dfb99eb2952551279cf96fe453970cbd63a2d1bd9f`. Prior candidate ZIP SHA-256 `d1f1317bf13b9c2764d426d92cf7d9131953dbf10fb6a7fd60d61c4167a3a288`. Candidate `.pyd` and Rust-input hashes were not changed by the copy. Recorded in candidate sidecar `debug_pdb_substitution`.
- After substitution, `require_native_only_bundle_delta` (imported helper; **no** `--base-seed`, **no** ledger write): `non_native_files_identical=true`, 148 non-native members, native bytes differ, ABI identical, `source_attribution=recorded`, `changed_source_inputs=["scrabble_native/src/movegen.rs"]`.
- All 21 recorded compile inputs (candidate sidecar; only `movegen.rs` hash/size differs from baseline):

| path | SHA-256 | size |
| --- | --- | --- |
| `pyproject.toml` | `41c6379f3d16585bc0181850ed36b9b39c160251e55464debffe360973da23c9` | 580 |
| `scrabble_native/Cargo.lock` | `56331b9f3330f53bb928de99967b68c6b67ceec335e90e8da6ed4617b85f5c44` | 3391 |
| `scrabble_native/Cargo.toml` | `8bb5a62fb85c30df943b2b92e41333862f1624afdb2d12700a43fc431f40b7ba` | 320 |
| `scrabble_native/src/board.rs` | `3c06f111aedc402d7f2b651c74bd3cfb60b4be53f2c04fb35854fa72559eb429` | 9821 |
| `scrabble_native/src/endgame.rs` | `da57a920bfe69b045dd7b313076dbac3e682892e93575e2d55cefa5b33da7c80` | 212753 |
| `scrabble_native/src/evaluate.rs` | `9ce9b1ba60f283c0ca8b63c183e8d0e21e824f272095cbc13482ae0f239e879a` | 11095 |
| `scrabble_native/src/gaddag.rs` | `cb7b263c7b08262e804fedca6d5e2b0ba15b4a591ebfbfa2b2ea3d6efaddad64` | 15846 |
| `scrabble_native/src/game.rs` | `fde2992c0e9ce6b91fa0db655bc3c8ebaf50cd5bbcc8576c848a0457ea6e289d` | 10924 |
| `scrabble_native/src/heuristic.rs` | `07014dc217fed2bdc897340077eedd3c04a1287658233bf214d16bdc6e748708` | 551 |
| `scrabble_native/src/ismcts.rs` | `266121fd7b73774ef0030c077627a2cca00b5f24cbf4080b8ddf86de91005395` | 2818 |
| `scrabble_native/src/klv2.rs` | `0899fad91d36707ccf5907192442c1bb0b94f828caa443acec4a9cedf7b49c4a` | 13129 |
| `scrabble_native/src/kwg.rs` | `77dad94b23b3228eac82f63991fa753915c6cde9ed7736918cb3fbba1333bcf9` | 11680 |
| `scrabble_native/src/lib.rs` | `0d8ec64102174c0b4f751c751578cd82c003654d0037cfe39b1fded861837d1f` | 118105 |
| `scrabble_native/src/mccfr.rs` | `e6595b5e283646f6756521ff5237e7a89e14a6c70c2e9ccbc756de6384708470` | 4819 |
| `scrabble_native/src/movegen.rs` | `cc7caf0af1713aa5cdf03d660a345721cdf1fd0b63d2e7c0709cf4e42698ade8` | 119490 |
| `scrabble_native/src/parity/mod.rs` | `bdfa0c37cc1d1d8c91f1f0709be875cdf61cc9999411ee786e0b533ad8976203` | 191 |
| `scrabble_native/src/py_rng.rs` | `44142d32d26801838e3b59b95c22c07e2807e3acf1cfffec151ff95e9fb49ab5` | 2606 |
| `scrabble_native/src/rules.rs` | `65248d867bbc30fee286e726d5a586a3b35a04ca80d3fdc4fa99646625299566` | 2295 |
| `scrabble_native/src/score.rs` | `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` | 12794 |
| `scrabble_native/src/search.rs` | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` | 476990 |
| `scrabble_native/src/trie.rs` | `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` | 7517 |
- Both bundles must be ABI-identical (`cp313-win_amd64`) with byte-identical non-native members. Outer sidecars must record all Rust build-input hashes. Source-input delta must be **exactly** `movegen.rs`. Missing source hashes → attribution `unproven` → keep **FAIL**.
- Local Windows host, CPython 3.13 amd64, local NWL23, Rust/native, WESPA double, frozen heuristic, depth-1 search with 6 candidates × 4 trials, max-score reply evaluation, legacy rollout. Serial arm order. Identical settings both arms.

This freeze is **current tested correctness-gate snapshot; baseline match identity unproven** vs the four-game `20298311`–`20298314` arm. Not promotion.

## Protocol

- Proposed fresh **paired** block (keep/revert court): base seed `20298395`, **40** paired games (`20298395`–`20298434`); alternating starter; same seeds both isolated arms. Status **`CONSUMED`** in `docs/plan/benchmark-seeds.md`. Do not reuse `20298311`–`20298474`.
- Runner: `python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed 20298395 --games 40` (`benchmarks/paired_engine_benchmark.py`; `docs/plan/benchmark-seeds.md` Root AGENTS.md harness seed lifecycle). `--validate-only` is read-only and must not mutate the ledger. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.
- Runner also runs 20 alternating movegen timing batches (3 warmup, 20 timed generations per arm) on the frozen after-one-greedy opening.
- Record paired movegen throughput, per-game outcomes/spreads/wall, 95% CIs, seed lifecycle, loaded module paths/native hashes, ZIP hashes, source-input deltas.
- **Internal frozen-heuristic pre-screen only.** Not Macondo. Not promotion. Not a champion/default change. Game wall includes runner/heuristic overhead (proxy only). Do not emit or use Win Rate vs Macondo.

### Supplemental root `benchmark.py` (descriptive only; not keep/revert)

User-required **literal** single-bundle root harness, **explicitly supplemental**. Register the planned command:

`python3 benchmarks/benchmark.py --base-seed 20298435 --games 40`

Windows execution may use `mitsake/.venv/Scripts/python.exe` for the **same** script and args (`mitsake/.venv/Scripts/python.exe benchmarks/benchmark.py --base-seed 20298435 --games 40`).

- Fresh **40**-game block `20298435`–`20298474` (distinct from the paired block). Status **`CONSUMED`**.
- Reports **standalone** `Moves/Sec` and heuristic `score_rate` / mean spread vs the **frozen heuristic** on that block.
- **Non-comparative** to the pinned paired baseline zip. **Not** Macondo. **Not** a promotion criterion. **Not** a substitute for the paired bundle gate. Do **not** use its metrics as keep/revert, as a ratio vs `BENCH-scan-line-start-reach-baseline.zip`, or as Win Rate vs Macondo.
- The 4-game `20298311`–`20298314` root result remains **preliminary only** and is a different consumed block; do not treat this 40-game supplemental run as a continuation of that four-game arm.

## Dual reservation (both blocks)

Both exact ranges are **`CONSUMED`** in `docs/plan/benchmark-seeds.md` and remain distinct. Next unused official seed **20298475** (TASK.md / checkpoint only; not in the lifecycle table).

## Preregistered gates (fixed before results)

Keep **only** if **all** of the following hold. Otherwise **FAIL / REVERT** only this cycle's `movegen.rs` change (no `git reset --hard`), and log the **exact** failed check. Do not change these criteria after seeing numbers.

| Check | Pass |
| --- | --- |
| Rust tests | Native crate tests complete (`cargo test` under `mitsake/scrabble_native` or the crate's documented equivalent). Environment/tooling failure is not keep. |
| Full pytest | `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (`CONSTRAINTS.md`). |
| Source-input delta | Recorded hashes; **exactly** `scrabble_native/src/movegen.rs` differs; `search.rs` and every other compile input match the freeze sidecar. |
| Non-native bundle | Byte-identical non-native zip members; native ABI equal. |
| Primary: legal-play throughput | Geometric candidate/baseline legal-play rate; paired 95% CI **lower bound > 1.00**. Missing metric = fail. |
| Guardrail: game wall | Geometric candidate/baseline game-wall ratio; paired 95% CI **upper bound < 1.00**. Missing metric = fail. |
| Correctness | Exact equality of `outcome_a` and `spread_a` on **40/40** pairs. Report score-rate and spread deltas and 95% CIs regardless. |

Inconclusive CI, any outcome/spread mismatch, non-native delta, ABI mismatch, or unproven source attribution → **FAIL / REVERT**.

## Implementation scope (in `movegen.rs`; keep/revert gates unchanged)

One identity change on the **max-score** terminal `record` path in `scan_line`. Use `compact_placement_key` + `HashSet<u128>` instead of sorted `Vec` / `HashSet<Vec<...>>` for that branch only (both `generate_plays_max_score` entry points). Preserve left-neighbor / play-through handling and all other dedup modes. Do not change context caches, cross-masks, GADDAG/trie, search allocation, or defaults.

### Domain, hot path, tests

- **Rack-size domain:** packing is claimed injective only for ≤7 newly placed tiles, cell 0–224, letter 0–26, blank flag. `compact_placement_key` truncates with `.min(7)`; longer placements are out of domain.
- **Existing local test:** `compact_keys_are_order_independent_and_distinguish_legal_fields` (order independence; distinguishes shorter vs 7-tile, blank vs non-blank, corner cells). Keep it. Add max-score **count and `max_score` parity** vs the current `Vec` key on empty-board, through-tiles, blanks, seven-tile plays, and a position that currently hits duplicate terminals.
- **Hot path:** every unique or duplicate terminal currently allocates a `Vec`, sorts, and hashes a variable-length tuple vector. Duplicates return before `placement_score_total`. Compact key keeps a stack `[u16; 7]` sort plus `u128` hash. Duplicate-terminal **rate** on this generator is **not measured** in this prereg (see unresolved).
- **Risks:** a packing collision would drop unique counts / possibly `max_score` (false duplicate). A non-equivalent key would change counts. Other record modes must stay on the `Vec` path so softmax/equity/best/all semantics stay unchanged. M-329's 9.78% softmax-stream result must not be cited as this screen's throughput.

## Reservation status

- Paired keep/revert: `20298395`–`20298434` (**n=40**). Ledger row exists. Status **`CONSUMED`**.
- Supplemental root `benchmark.py`: `20298435`–`20298474` (**n=40**). Ledger row exists. Status **`CONSUMED`**.
- Relative to consumed official seeds `20298311`–`20298394` (ledger rows `20298311`/`20298315`/`20298355` only), both blocks were **fresh** and **non-overlapping** at reservation. Next unused official seed **20298475**. `--overwrite` must not invent either block.

## Outer sidecar porcelain redaction

`--validate-only` JSON seed overlap scanning tokenizes **every string** in experiment `*.json`, including `status_porcelain`. This preregistration filename contains the exact 8-digit token `20298395` and is not a match invocation.

The candidate outer sidecar replaces that one porcelain path fragment with `BENCH-compact-maxscore-dedup-2026-12-06-<REDACTED_RESERVED_BASE_SEED>-preregistration.md` and records `status_porcelain_normalization` (`kind=explicit_redaction_not_game_use`). The original 8-digit token is kept in `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-06-compact-maxscore-dedup-candidate-snapshot.md`. Frozen ZIP bytes were not rewritten for the redaction. Do not copy the 8-digit token or supplemental token `20298435` back into experiment JSON (this markdown prereg is not a match invocation).

## Status / results

**FAIL / REVERTED.** Gates in the table above were **not** changed after seeing numbers.

Recorded pre-match tests (not re-run at closeout): full Rust `cargo test` **135 passed, 4 ignored**; full Mitsake pytest **1606 passed, 1 skipped**; release `maturin develop` passed.

Paired runner exit **0**. Baseline legal plays/s **210480.4028**, candidate **225942.6372**; geometric ratio **1.0726034**, 95% CI **[1.0336313, 1.1130448]** (primary throughput **PASS**). Game-wall geometric ratio **0.9965065**, 95% CI **[0.9895547, 1.0035072]** (upper **< 1.00** **FAIL** because CI includes 1). Exact outcomes/spreads **40/40**; both `score_rate` **0.40** (16-0-24); mean spread **−15.75**, 95% CI **[−48.61, +17.11]**. Keep **FAIL** because wall-time improvement was **not confirmed**. Do **not** call this a measured wall regression. Internal heuristic pre-screen only; not Macondo; not promotion.

Standalone root `benchmarks/benchmark.py` exit **0** on **20298435**–**20298474**: Moves/Sec **319955.8682**, `score_rate` **0.55** (22-0-18), 95% CI **[0.3938610, 0.7061390]**; mean spread **+2.425**, 95% CI **[−26.3767, +31.2267]**. Descriptive frozen-heuristic result only; **not** comparable to the paired native ratio; **not** a keep/revert override.

Restored **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD (blob `888864e878a6e096b059a5e1c29b50ecef1e7545`). No `git reset --hard`. No commit. Bundles and JSON retained. Next unused official seed **20298475**.
