---
title: Paired native pre-screen preregistration — stack-score-spans
audience: agent
agent_load: optional
date: 2026-12-06
candidate: stack-score-spans
proposed_paired_base_seed: 20298475
proposed_paired_games: 40
proposed_paired_range: 20298475-20298514
proposed_root_base_seed: 20298515
proposed_root_games: 40
proposed_root_range: 20298515-20298554
reservation: consumed_fail_reverted
implementation: candidate_zip_frozen
---

# Paired native pre-screen: stack score spans (`score.rs` only)

**Status:** **FAIL / REVERTED**. Paired block **20298475–20298514** **CONSUMED**. Supplemental root block **20298515–20298554** **CONSUMED**. Keep/revert gates in the table below were **unchanged** after seeing results. Exact failed check: primary legal-play geometric CI **lower bound is not > 1.00** (CI includes 1). Game-wall geometric CI **did** pass (upper **< 1.00**). Do **not** claim a measured throughput regression. Restored only `mitsake/scrabble_native/src/score.rs` from HEAD.

Candidate name: **stack-score-spans**.

Prior keep/revert cycles on this ladder (last-board-context, scan-line start-reach, compact-maxscore-dedup) failed the **joint** confidence gates. Throughput-only improvements **did not** establish lower paired game wall time. Compact-maxscore-dedup passed legal-play geometric CI lower **> 1.00** and still **FAIL / REVERTED** because game-wall geometric CI upper was **not < 1.00** (CI includes 1). This preregistration does **not** relax those gates.

## Question and hypothesis

Can `mitsake/scrabble_native/src/score.rs` replace heap `Vec` span / face / cross-word buffers in `cross_span`, `placement_score_total`, and `placement_scored_play` with fixed stack arrays sized `BOARD_SIZE` (15) plus lengths and slices, raising legal-play throughput **and** lowering paired game wall time, while preserving scores, legality, metadata, bingo bonus, and word ordering?

I expect to observe: candidate/baseline legal-play geometric 95% CI lower **> 1.00** and game-wall geometric 95% CI upper **< 1.00**, with exact `outcome_a` / `spread_a` equality on 40/40 pairs. I would abandon the change if any preregistered gate fails (including missing metrics). Do not change criteria after seeing numbers.

## Source provenance (local)

This is a **local allocation encoding**, not a new scoring algorithm.

- `BOARD_SIZE = 15` in `mitsake/scrabble_native/src/board.rs`. A contiguous occupied run on one axis cannot exceed 15 squares.
- Rack placements are at most 7 (`RACK_SIZE` in `mitsake/scrabble_native/src/rules.rs`). Cross-span work is bounded by newly placed tiles, not by a second heap grow.
- Precedent: `board.rs` `cross_mask_at` already uses `[u8; BOARD_SIZE]` plus `before_len` / `after_len` and comments that every contiguous run fits one board dimension (stack buffers instead of per-cell allocation). Unit `cross_mask_stack_buffers_handle_maximum_adjacent_runs` documents that bound.
- `Trie::contains_word` already accepts `&[u8]` (`mitsake/scrabble_native/src/trie.rs`). Face buffers can stay on the stack and be passed as slices; no trie API change.

No Appel–Jacobson uniqueness claim. No code copied from external engines. Do not change `movegen.rs`, `search.rs`, GADDAG, Python, or champion defaults.

## Current heap sites (working `score.rs` now the candidate compile input)

Working-tree `mitsake/scrabble_native/src/score.rs` (candidate):

- SHA-256 `fcb7d49ad19bcde39defa12b0f59d86d10ef80dd6b332c0a07643c28fdaeb9fd` (size **20017**).
- Baseline freeze sidecar `scrabble_native/src/score.rs` remains `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` (size **12794**).
- HEAD `d4f07ba4`. This file is dirty vs HEAD (implementation).

Pre-implementation heap `Vec` construction (now replaced in working `score.rs`):

| Function | Heap buffers |
| --- | --- |
| `cross_span` | `Vec<(usize, usize)>` span; `Option<Vec<u8>>` cross-word faces. Singleton (`start == end`) returns `vec![(row, col)], None`. |
| `placement_score_total` | Main-axis `Vec<(usize, usize)>` span; `Vec<u8>` faces; then `cross_span` per placed tile. |
| `placement_scored_play` | Same span/face `Vec`s; `words: Vec<String>` still allocated for output metadata (not claimed as the hot-path win). |

`score_word` already takes `span: &[(usize, usize)]`. Stack arrays can be passed as `&buf[..len]`.

## Call paths (do not change callers)

- **Paired throughput / max-score record:** `generate_plays_max_score` → default `scan_line` `record` → `placement_score_total` (`movegen.rs` after other `track_*` returns). This path uses `cross_span` without building `ScoredPlacement`.
- **Game-wall / best-play / apply:** `placement_scored_play` also calls `cross_span` (metadata `words`, `main_word`, origin from `span[0]`). Used from `movegen.rs` `track_best` / `track_all` / other scored modes, `gaddag.rs`, `game.rs`, and `lib.rs` Python scoring. Game wall therefore includes scoring on this path even if max-score timing does not.

Do **not** change those callers. Expected **sole compile-input change** after implementation: `scrabble_native/src/score.rs`.

## Frozen comparison (baseline reuse; candidate zip built)

- Baseline ZIP (reuse; not rebuilt): `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-baseline.zip`, SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (re-hashed this freeze; size 1787406). Sidecar `BENCH-scan-line-start-reach-baseline.manifest.json`.
- Baseline native `.pyd`: SHA-256 `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`, ABI `cp313-win_amd64`.
- Baseline source-input tree digest: `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- Baseline `score.rs` SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` size 12794.
- Dirty `search.rs` SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` size 476990 — **byte-identical** to freeze sidecar (not this cycle’s delta).
- `movegen.rs` SHA-256 `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` size 112907 — **byte-identical** to freeze sidecar.
- Candidate ZIP: `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-candidate.zip`, SHA-256 `9b2cf028d086ea12c1519dd2800ac5410955579eb2363d97d054ce441c0d06c3` (1786765 B after PDB substitution). Outer sidecar `BENCH-stack-score-spans-candidate.manifest.json`. Prior (pre-PDB) ZIP SHA-256 `1503adbaee662dd15704065c247bc92bbecf765a0aead6ae165d3057417efa6c`.
- Candidate native `.pyd`: SHA-256 `5f6e2c6d7c046173c2feb61da81dd45fd9d95d9ab29662bde80552a6c5750d95`, ABI `cp313-win_amd64` (arcname `scrabble_native/scrabble_native.cp313-win_amd64.pyd`). Unchanged by the PDB copy.
- Candidate source-input tree digest: `ae5796c81e2d1f0b93d3b07251156b71b922ddd3c0368d56902858fd3080e6a9`. Sole compile-input change vs freeze: `scrabble_native/src/score.rs` SHA-256 `fcb7d49ad19bcde39defa12b0f59d86d10ef80dd6b332c0a07643c28fdaeb9fd` (size 20017).
- Baseline-PDB substitution (debug sidecar only; match legs load the `.pyd`): candidate ZIP member `scrabble_native/scrabble_native.pdb` was replaced with the exact baseline ZIP member bytes. Substituted PDB SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` (same as baseline). Replaced candidate PDB SHA-256 `2db1caa808b76e7965906167d90a338130802d52fce978455873bd22a574cb17`. Recorded in candidate sidecar `debug_pdb_substitution`.
- After substitution, imported `validate_engine_bundle` + `require_native_only_bundle_delta` (**no** `--base-seed`, **no** ledger write): `non_native_files_identical=true`, 148 non-native members, native bytes differ, ABI identical, `source_attribution=recorded`, `changed_source_inputs=["scrabble_native/src/score.rs"]`.
- All 21 recorded compile inputs (candidate sidecar; only `score.rs` hash/size differs from baseline):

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
| `scrabble_native/src/movegen.rs` | `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205` | 112907 |
| `scrabble_native/src/parity/mod.rs` | `bdfa0c37cc1d1d8c91f1f0709be875cdf61cc9999411ee786e0b533ad8976203` | 191 |
| `scrabble_native/src/py_rng.rs` | `44142d32d26801838e3b59b95c22c07e2807e3acf1cfffec151ff95e9fb49ab5` | 2606 |
| `scrabble_native/src/rules.rs` | `65248d867bbc30fee286e726d5a586a3b35a04ca80d3fdc4fa99646625299566` | 2295 |
| `scrabble_native/src/score.rs` | `fcb7d49ad19bcde39defa12b0f59d86d10ef80dd6b332c0a07643c28fdaeb9fd` | 20017 |
| `scrabble_native/src/search.rs` | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` | 476990 |
| `scrabble_native/src/trie.rs` | `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` | 7517 |
- Both bundles are ABI-identical (`cp313-win_amd64`) with byte-identical non-native members. Outer sidecars record all Rust build-input hashes. Source-input delta is **exactly** `score.rs`. Missing source hashes → attribution `unproven` → keep **FAIL**.
- Local Windows host, CPython 3.13 amd64, local NWL23, Rust/native, WESPA double, frozen heuristic, depth-1 search with 6 candidates × 4 trials, max-score reply evaluation, legacy rollout. Serial arm order. Identical settings both arms.

This freeze is **current tested correctness-gate snapshot; baseline match identity unproven** vs the four-game `20298311`–`20298314` arm. Not promotion.

## Protocol

- Proposed fresh **paired** block (keep/revert court): base seed `20298475`, **40** paired games (`20298475`–`20298514`); alternating starter; same seeds both isolated arms. **CONSUMED** after both arms + summary. Do not reuse `20298311`–`20298554`.
- Planned runner (after reservation): `python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed 20298475 --games 40` (`benchmarks/paired_engine_benchmark.py`; `docs/plan/benchmark-seeds.md` Root AGENTS.md harness seed lifecycle). `--validate-only` is read-only and must not mutate the ledger. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.
- Runner also runs 20 alternating movegen timing batches (3 warmup, 20 timed generations per arm) on the frozen after-one-greedy opening.
- Record paired movegen throughput, per-game outcomes/spreads/wall, 95% CIs, seed lifecycle, loaded module paths/native hashes, ZIP hashes, source-input deltas.
- **Internal frozen-heuristic pre-screen only.** Not Macondo. Not promotion. Not a champion/default change. Game wall includes runner/heuristic overhead (proxy only). Do not emit or use Win Rate vs Macondo.

### Supplemental root `benchmark.py` (descriptive only; not keep/revert)

User-required **literal** single-bundle root harness, **explicitly supplemental**. Register the planned command:

`python3 benchmarks/benchmark.py --base-seed 20298515 --games 40`

Windows execution may use `mitsake/.venv/Scripts/python.exe` for the **same** script and args (`mitsake/.venv/Scripts/python.exe benchmarks/benchmark.py --base-seed 20298515 --games 40`).

- Fresh **40**-game block `20298515`–`20298554` (distinct from the paired block). **CONSUMED** (descriptive root harness).
- Reports **standalone** `Moves/Sec` and heuristic `score_rate` / mean spread vs the **frozen heuristic** on that block.
- **Non-comparative** to the pinned paired baseline zip. **Not** Macondo. **Not** a promotion criterion. **Not** a substitute for the paired bundle gate. Do **not** use its metrics as keep/revert, as a ratio vs `BENCH-scan-line-start-reach-baseline.zip`, or as Win Rate vs Macondo.
- The 4-game `20298311`–`20298314` root result remains **preliminary only**. The 40-game `20298435`–`20298474` root result remains descriptive and **CONSUMED**. This planned block is a new descriptive run, never a gate override.

## Dual reservation (required before either run)

Both exact ranges were `RESERVED_NOT_INVOKED` in `docs/plan/benchmark-seeds.md` **before either** the paired match or the supplemental root run. They are **separate** 40-game blocks, fresh relative to consumed `20298311`–`20298474`, and **must not overlap**. Both rows are now **CONSUMED**. Do **not** reuse either range.

Next unused official seed: **20298555** (TASK.md / checkpoint only; not a lifecycle-table pointer).

## Preregistered gates (fixed; identical to established paired court)

Keep **only** if **all** of the following hold. Otherwise **FAIL / REVERT** only this cycle’s `score.rs` change (no `git reset --hard`), and log the **exact** failed check. Do not change these criteria after seeing numbers.

| Check | Pass |
| --- | --- |
| Rust tests | Native crate tests complete (`cargo test` under `mitsake/scrabble_native` or the crate's documented equivalent). Environment/tooling failure is not keep. |
| Full pytest | `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (`CONSTRAINTS.md`). |
| Source-input delta | Recorded hashes; **exactly** `scrabble_native/src/score.rs` differs; `movegen.rs`, `search.rs`, and every other compile input match the freeze sidecar. |
| Non-native bundle | Byte-identical non-native zip members; native ABI equal. |
| Primary: legal-play throughput | Geometric candidate/baseline legal-play rate; paired 95% CI **lower bound > 1.00**. Missing metric = fail. |
| Guardrail: game wall | Geometric candidate/baseline game-wall ratio; paired 95% CI **upper bound < 1.00**. Missing metric = fail. |
| Correctness | Exact equality of `outcome_a` and `spread_a` on **40/40** pairs. Report score-rate and spread deltas and 95% CIs regardless. |

Inconclusive CI, any outcome/spread mismatch, non-native delta, ABI mismatch, or unproven source attribution → **FAIL / REVERT**.

Full `cargo test` and full pytest remain required. Native-only zip delta/ABI remains required.

## Implementation scope (`score.rs` only; implemented in working tree)

Replace heap `Vec` spans and face/cross-word buffers in `cross_span`, `placement_score_total`, and `placement_scored_play` with `[T; BOARD_SIZE]` plus length, using slices for `score_word` and `Trie::contains_word`. Preserve:

- Numeric scores (letter premiums, word premiums, bingo `placed.len() == 7` → +50).
- Legality (`None` on occupied cells, gaps, main word length `< 2`, illegal main or cross words).
- Singleton cross: `start == end` still means **no** cross-word (`None` faces), not a one-letter dictionary check.
- `ScoredPlacement` fields: `score`, `main_word`, `words` (main first, then crosses in **placement order**), `row`/`col` from `span[0]`, `horizontal`, `placements` equal to input `placed` (same order).
- `beats_incumbent` / `tie_key_gt` inputs unchanged.

Do **not** change movegen/search/Python, cross-masks, GADDAG, or defaults.

### Domain

- Contiguous board-axis span length **≤ 15**.
- Newly placed tiles **≤ 7**.
- Arrays of length 15 are sufficient for any legal span; overflow is a **bug** (must fail tests, not silently truncate).

### Potential risks (must remain equivalent)

- Bounds / off-by-one on start/end walks (`start > 0` / `end < BOARD_SIZE - 1` vs `cross_span` ±`dr`/`dc`).
- Singleton cross treated as a word or omitted incorrectly.
- Invalid gaps: empty cell inside `[start, end]` must still return `None`.
- Blank / premium scoring: `face_value` zeros blanks; premiums apply only on new squares (`score_word`).
- Output `words` / `main_word` / `placements` byte-identical to current semantics (ordering and UTF-8 faces `b'A' + letter_idx`).
- `score_word` `expect("gap in word")` if span construction diverges from occupancy.

## Outer sidecar porcelain redaction

`--validate-only` JSON seed overlap scanning tokenizes **every string** in experiment `*.json`, including `status_porcelain`. This preregistration filename contains the exact 8-digit token `20298475`. The planned supplemental block token is `20298515`. Those filenames are **not** match invocations.

The candidate outer sidecar replaces the untracked preregistration path fragment with `BENCH-stack-score-spans-2026-12-06-<REDACTED_RESERVED_BASE_SEED>-preregistration.md` and records `status_porcelain_normalization` (`kind=explicit_redaction_not_game_use`). The supplemental token was **not** present in raw porcelain (`root_base_present_before_normalization=false`); the replacement token `<REDACTED_PROPOSED_ROOT_BASE_SEED>` is recorded for that scan. Original 8-digit tokens live in `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-06-stack-score-spans-candidate-snapshot.md` and this markdown prereg (not a match invocation). Frozen ZIP bytes were not rewritten for the redaction. Do not copy those tokens back into experiment JSON.

## Unresolved assumptions (not hidden)

1. **Allocation share vs walk:** Fraction of `generate_plays_max_score` time spent in `placement_score_total` heap growth versus trie `walk` / `record` is **unmeasured**. Stack spans may be a small slice of legal-play time.
2. **Python / search wall dominance:** Paired game wall includes Python orchestration, frozen-heuristic opponent, and native search (`search.rs` dirty vs HEAD but frozen as compile input). Prior cycles show legal-play throughput can rise while wall CI still includes 1. This candidate may pass throughput and still fail the wall gate.
3. **`placement_scored_play` String allocations** for `words` / `main_word` remain; this cycle does not claim those heap costs.
4. **Baseline match identity** vs four-game `20298311` arm remains **unproven**.
5. Candidate zip, PDB substitution, native `.pyd` hashes, and imported native-only delta **exist** (this freeze).
6. Proposed seeds were **fresh** at reservation (JSON scan empty; ledger remainder overlap none; lifecycle rows absent). Both rows are now **CONSUMED**. Do not reuse `20298475`–`20298554`.

## Status / results

**FAIL / REVERTED.** Gates in the table above were **not** changed after seeing numbers.

Recorded pre-match tests (not re-run at closeout): full Rust `cargo test` **139 passed, 4 ignored**; full Mitsake pytest **1606 passed, 1 skipped**; release `maturin develop` passed.

Paired runner exit **0**. Baseline legal plays/s **169786.9722**, candidate **181037.4221**; geometric ratio **1.0685684**, 95% CI **[0.9720569, 1.1746622]** (primary throughput **FAIL**; CI includes 1). Game-wall geometric ratio **0.9891409**, 95% CI **[0.9797852, 0.9985859]** (upper **< 1.00** **PASS**). Exact outcomes/spreads **40/40**; both `score_rate` **0.50** (20-0-20); mean spread **+16.575**, 95% CI **[−19.2484, +52.3984]**. Keep **FAIL** because the primary throughput confidence gate failed. Do **not** call this a measured throughput regression. Internal heuristic pre-screen only; not Macondo; not promotion.

Standalone root `benchmarks/benchmark.py` exit **0** on **20298515**–**20298554**: Moves/Sec **247339.2753**, `score_rate` **0.525** (21-0-19), 95% CI **[0.3682707, 0.6817293]**; mean spread **+0.175**, 95% CI **[−32.7560, +33.1060]**. Descriptive frozen-heuristic result only; **not** comparable to the paired native ratio; **not** a keep/revert override.

Restored **only** `mitsake/scrabble_native/src/score.rs` from HEAD (blob `24c078ae407abb454293e36448d1e35f7a4907a4`; HEAD blob SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6`). No `git reset --hard`. No commit. Bundles and JSON retained. Next unused official seed **20298555**.
