---
title: Paired native pre-screen preregistration — contiguous-trie-edges
audience: agent
agent_load: optional
date: 2026-12-06
candidate: contiguous-trie-edges
proposed_paired_base_seed: 20298555
proposed_paired_games: 40
proposed_paired_range: 20298555-20298594
proposed_root_base_seed: 20298595
proposed_root_games: 40
proposed_root_range: 20298595-20298634
reservation: not_reserved_this_session
implementation: prereg_before_source_edit
---

# Paired native pre-screen: contiguous trie edges (`trie.rs` only)

**Status:** preregistered **before** any `trie.rs` edit. **No seed reservation or invocation in this session.** Keep/revert gates below are **identical** to the established paired court (not relaxed after prior FAIL / REVERTED cycles).

Candidate name: **contiguous-trie-edges**.

Execution update: The paired and supplemental blocks were `RESERVED_NOT_INVOKED`, then **RETIRED** without invocation after the full pytest metadata gate failed. No paired or root benchmark ran. No speed or strength inference. No retry this cycle.

Correctness update: Full `cargo test` finished with 138 passed, 0 failed, and 4 ignored in 448.94 seconds. `maturin develop --release` built and installed the CPython 3.13 Windows extension. Full pytest: **1605 passed, 1 skipped, 1 failed** in 1056.28s (`test_lifecycle_section_does_not_name_next_fresh_seed`: TASK still named next unused official seed **20298555** after reservation). Keep **FAIL / REVERTED**. Restored only `trie.rs` to LF baseline SHA-256 `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0`. Installed candidate `.pyd` `af64c7244857884bdc65bc0afac9ec83be6ada5c261d94ba5d03be939ecbac95` replaced from the baseline zip member `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`.

Bundle validation passed before the pytest failure (historical; unused for keep/revert). `BENCH-contiguous-trie-edges-candidate.zip` has SHA-256 `14b65488ec186d662ad102ca58c99710317f8a2026c4da25ddd28acc94e6d238`. Its compiled extension has SHA-256 `af64c7244857884bdc65bc0afac9ec83be6ada5c261d94ba5d03be939ecbac95`. The bundle preserves all 148 non-native members byte for byte and uses the same `cp313-win_amd64` ABI. The validator attributes the sole compile input change to `scrabble_native/src/trie.rs`. Paired `--validate-only` had passed with the reserved block; that block was never invoked and is now **RETIRED**.

Prior keep/revert cycles on this ladder (last-board-context, scan-line start-reach, compact-maxscore-dedup, stack-score-spans) failed the **joint** confidence gates. This preregistration does **not** relax those gates. RESEARCH_LOG has **no** prior contiguous/flat letter-child buffer / offsets-array trie-layout hypothesis (not a FAIL-repeat).

## Pre-edit verification (this session)

- `mitsake/scrabble_native/src/trie.rs` is **git-clean** (`git diff --exit-code` exit 0). Working SHA-256 `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` size **7517** (LF; matches freeze sidecar).
- Pinned baseline ZIP: `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-baseline.zip`, SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`. Sidecar `BENCH-scan-line-start-reach-baseline.manifest.json`. Native source-input tree digest `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- All **21** freeze `native_source_inputs` hashes match **git-normalized (LF)** working-tree bytes. Twenty files also match raw working-tree SHA-256. Working `score.rs` is CRLF-smudged (raw SHA-256 `160ce90e7f0f77809a59ddad24dfe8a7f17251578e738b4b0917d3f7f10de77a` size 13225); LF SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` size **12794** matches the sidecar. `git hash-object` / `HEAD:mitsake/scrabble_native/src/score.rs` blob `24c078ae407abb454293e36448d1e35f7a4907a4`; `git diff --exit-code -- score.rs` exit **0**. Same CRLF note as the stack-score-spans closeout. **Not** a source-content mismatch; cycle proceeds.
- Dirty `search.rs` remains SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` size 476990 — byte-identical to freeze sidecar (not this cycle’s delta).
- HEAD `d4f07ba4`.

## Question and hypothesis

Can `mitsake/scrabble_native/src/trie.rs` replace per-node `Vec<u8>` / `Vec<u32>` letter and child edge vectors with **one** flat `letters: Vec<u8>` and **one** flat `children: Vec<u32>`, indexed by a single `offsets: Vec<usize>` such that node `n` owns the half-open range `offsets[n]..offsets[n+1]`, raising legal-play throughput **and** lowering paired game wall time, while preserving serialized input acceptance and errors, edge order, first-match `child`, terminals, and all public APIs?

I expect to observe: candidate/baseline legal-play geometric 95% CI lower **> 1.00** and game-wall geometric 95% CI upper **< 1.00**, with exact `outcome_a` / `spread_a` equality on 40/40 pairs. I would abandon the change if any preregistered gate fails (including missing metrics). Do not change criteria after seeing numbers.

## Source provenance (local)

This is a **local storage encoding**, not a new lexicon or walk algorithm.

- Current layout (`Trie`): `terminal: Vec<bool>`, `edges_letter: Vec<Vec<u8>>`, `edges_child: Vec<Vec<u32>>`. `edges(node)` returns `(&self.edges_letter[i], &self.edges_child[i])`. `child` linearly scans that node’s letter vec and returns the **first** matching child’s `u32`.
- Both `scan_line` hot paths in `movegen.rs` `walk` already use that public API: occupied cells call `trie.child(node, letter_idx)`; empty cells call `trie.edges(node)` and iterate `letters`/`children` in stored order (mask + rack). No caller change.
- CSR-style adjacency (offsets + packed neighbors) is a standard sparse-graph encoding. No Appel–Jacobson uniqueness claim. No code copied from external engines. Do not change `movegen.rs`, `score.rs`, `search.rs`, GADDAG, Python, or champion defaults.

## Current layout (working `trie.rs` = baseline compile input)

Working-tree `mitsake/scrabble_native/src/trie.rs` (pre-edit baseline):

- SHA-256 `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` (size **7517**).
- Baseline freeze sidecar same hash/size.
- HEAD `d4f07ba4`. File is **clean** vs HEAD.

## Call paths (do not change callers)

- **Paired throughput / max-score record:** `generate_plays_max_score` → default `scan_line` `walk` → `trie.child` on occupied tiles and `trie.edges` on empty squares; `record` → `placement_score_total`.
- **Game-wall / best-play / apply:** same `walk` plus `is_terminal` / `contains_word` / `cross_letter_mask` (the latter two call `child`).
- Other public users: `bingo_rack_patterns` (`edges`), `endgame.rs` (`child`/`is_terminal`), `lib.rs` `Trie::from_bytes`.

Do **not** change those callers. Expected **sole compile-input change** after implementation: `scrabble_native/src/trie.rs`.

## Frozen comparison (baseline reuse; candidate zip **not** built this session)

- Baseline ZIP (reuse; not rebuilt): SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (size 1787406). Native `.pyd` `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`, ABI `cp313-win_amd64`.
- Baseline source-input tree digest: `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- Candidate ZIP: **not created this session** (prereg + `trie.rs` implementation + focused tests only).
- Identity: **current tested correctness-gate snapshot; baseline match identity unproven** vs the four-game `20298311`–`20298314` arm. Not promotion.

All 21 recorded compile inputs (baseline sidecar; after implementation only `trie.rs` may differ):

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
| `scrabble_native/src/score.rs` | `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` | 12794 |
| `scrabble_native/src/search.rs` | `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` | 476990 |
| `scrabble_native/src/trie.rs` | `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` | 7517 |

Local Windows host, CPython 3.13 amd64, local NWL23, Rust/native, WESPA double, frozen heuristic, depth-1 search with 6 candidates × 4 trials, max-score reply evaluation, legacy rollout. Serial arm order. Identical settings both arms.

## Protocol

- Proposed fresh **paired** block (keep/revert court): base seed `20298555`, **40** paired games (`20298555`–`20298594`); alternating starter; same seeds both isolated arms. **Not reserved this session.** Do not reuse `20298311`–`20298554`.
- Planned runner (after a later reservation): `python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed 20298555 --games 40`. `--validate-only` is read-only. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.
- Runner also runs 20 alternating movegen timing batches (3 warmup, 20 timed generations per arm) on the frozen after-one-greedy opening.
- Record paired movegen throughput, per-game outcomes/spreads/wall, 95% CIs, seed lifecycle, loaded module paths/native hashes, ZIP hashes, source-input deltas.
- **Internal frozen-heuristic pre-screen only.** Not Macondo. Not promotion. Not a champion/default change. Do not emit or use Win Rate vs Macondo.

### Supplemental root `benchmark.py` (descriptive only; not keep/revert)

User-required **literal** single-bundle root harness, **explicitly supplemental**. Register the planned command:

`python3 benchmarks/benchmark.py --base-seed 20298595 --games 40`

Windows execution may use `mitsake/.venv/Scripts/python.exe` for the **same** script and args.

- Proposed **40**-game block `20298595`–`20298634` (distinct from the paired block). **Not reserved this session.**
- Reports **standalone** `Moves/Sec` and heuristic `score_rate` / mean spread vs the **frozen heuristic**.
- **Non-comparative** to the pinned paired baseline zip. **Not** Macondo. **Not** a promotion criterion. **Not** a substitute for the paired bundle gate. Do **not** use its metrics as keep/revert.

## Dual reservation (required before either run; **not this session**)

Both exact ranges must be `RESERVED_NOT_INVOKED` in `docs/plan/benchmark-seeds.md` **before either** the paired match or the supplemental root run. They are **separate** 40-game blocks, fresh relative to consumed `20298311`–`20298554`, and **must not overlap**. **This session does not write the ledger and does not invoke either block.**

Next unused official seed until reservation: **20298555** (TASK.md / checkpoint only; not a lifecycle-table pointer).

## Preregistered gates (fixed; identical to established paired court)

Keep **only** if **all** of the following hold. Otherwise **FAIL / REVERT** only this cycle’s `trie.rs` change (no `git reset --hard`), and log the **exact** failed check. Do not change these criteria after seeing numbers.

| Check | Pass |
| --- | --- |
| Rust tests | Native crate tests complete (`cargo test` under `mitsake/scrabble_native` or the crate's documented equivalent). Environment/tooling failure is not keep. |
| Full pytest | `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (`CONSTRAINTS.md`). |
| Source-input delta | Recorded hashes; **exactly** `scrabble_native/src/trie.rs` differs; `movegen.rs`, `score.rs`, `search.rs`, and every other compile input match the freeze sidecar (LF / git-normalized). |
| Non-native bundle | Byte-identical non-native zip members; native ABI equal. Native-only zip delta required. |
| Primary: legal-play throughput | Geometric candidate/baseline legal-play rate; paired 95% CI **lower bound > 1.00**. Missing metric = fail. |
| Guardrail: game wall | Geometric candidate/baseline game-wall ratio; paired 95% CI **upper bound < 1.00**. Missing metric = fail. |
| Correctness | Exact equality of `outcome_a` and `spread_a` on **40/40** pairs. Report score-rate and spread deltas and 95% CIs regardless. |

Inconclusive CI, any outcome/spread mismatch, non-native delta, ABI mismatch, or unproven source attribution → **FAIL / REVERT**.

Full `cargo test` and full pytest remain required. Native-only zip delta/ABI remains required.

## Implementation scope (`trie.rs` only; after this prereg)

Replace per-node `edges_letter` / `edges_child` with:

- `letters: Vec<u8>` — packed edge letters in serialization order
- `children: Vec<u32>` — packed child node ids, parallel to `letters`
- `offsets: Vec<usize>` — length `n+1`; node `n` range `offsets[n]..offsets[n+1]`

Keep `offsets` as **`usize`** unless a later cycle documents a clear reason otherwise. Preserve:

- `from_bytes` acceptance of the existing little-endian node stream; error **strings and conditions** (`trie header`, `trie has zero nodes`, `trie node`, `trie edges`, `trie letter`, `trie child`).
- Edge **order** as stored (no sort). Duplicate letters: `child` returns the **first** match; `edges` still exposes every stored pair.
- `is_terminal`, `edges`, `child`, `cross_letter_mask`, `contains_word`, `bingo_rack_patterns`, `Clone`.
- Public API signatures unchanged.

Focused synthetic tests **inside** `trie.rs` only as needed: empty edges; multiple edges; unsorted and duplicate edges; first-match `child`; clone equivalence. Do **not** open or transmit NWL23 or other lexicon/game files.

Do **not** change movegen/search/score/Python or defaults.

## Unresolved assumptions (not hidden)

1. **Layout share vs walk:** Fraction of `generate_plays_max_score` time spent in per-node `Vec` indirection versus GADDAG/trie letter tests is **unmeasured**. Contiguous edges may be a small slice of legal-play time.
2. **Python / search wall dominance:** Paired game wall includes Python orchestration, frozen-heuristic opponent, and native search (`search.rs` dirty vs HEAD but frozen as compile input). Prior cycles show legal-play throughput can rise while wall CI still includes 1, or vice versa.
3. **`offsets` width:** `usize` matches slice indexing; a later `u32` packing is a **different** hypothesis.
4. **Baseline match identity** vs four-game `20298311` arm remains **unproven**.
5. Candidate zip and paired/root matches are **out of scope this session**.
6. Proposed seeds are **not reserved**. Do not invoke `20298555`–`20298634` until a later session reserves them.

## Outer sidecar porcelain redaction (when a zip is later frozen)

`--validate-only` JSON seed overlap scanning tokenizes **every string** in experiment `*.json`, including `status_porcelain`. This preregistration filename does **not** contain an 8-digit seed token. Planned seeds live in this markdown and TASK/checkpoint text, **not** as a match invocation. Do not copy those tokens into experiment JSON porcelain without redaction.

## Status / results

**FAIL / REVERTED (pytest metadata gate; no match).** Full cargo **138 passed, 4 ignored**; release built; pytest **1605 passed, 1 skipped, 1 failed**. Hypothesis unmeasured. Seeds **RETIRED**. `trie.rs` restored to LF baseline. Candidate zip retained. No keep/revert court.
