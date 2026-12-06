---
title: Paired native pre-screen preregistration — fused-word-score
audience: agent
agent_load: optional
date: 2026-12-06
candidate: fused-word-score
proposed_paired_base_seed: 20298635
proposed_paired_games: 40
proposed_paired_range: 20298635-20298674
proposed_root_base_seed: 20298675
proposed_root_games: 40
proposed_root_range: 20298675-20298714
reservation: reserved_and_consumed
implementation: prereg_before_source_edit
---

# Paired native pre-screen: fused word-span scoring (`score.rs` only)

**Status:** preregistered **before** any `score.rs` content edit. The two seed blocks were reserved only after the full correctness gate passed; both runs completed. The original keep/revert gates below were applied unchanged.

Candidate name: **fused-word-score**.

Implementation verification: all eight focused Rust scoring tests passed. The final `score.rs` SHA-256 is `519bd15dc4d25260a089f20dde0dc935c9f619ffb9cb575b58e045dac5c5c95a`. It is the only raw compile input that differs from the baseline manifest. The full Rust, release build, and Python pipeline is running. The candidate packager is prepared and passed Python's syntax check. It will copy the frozen Python files and replace only the compiled extension. Neither block has been reserved or invoked.

The full Rust suite finished in 407.00 seconds with 140 passed, 0 failed, and 4 ignored. The release build installed successfully. The candidate archive `BENCH-fused-word-score-candidate.zip` has SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`. Its CPython 3.13 Windows AMD64 extension has SHA-256 `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`. Bundle validation confirmed all 148 non-native files match the pinned baseline byte for byte, the ABI is identical, and the sole changed compile input is `scrabble_native/src/score.rs`. Full pytest is still running. Both seed blocks remain unreserved.

The read-only seed preflight found no ledger overlap, experiment JSON overlap, existing lifecycle rows, or existing benchmark output paths for either proposed block. `TASK.md` has one next-unused pointer. Run lifecycle validation again after reservation and before invoking either benchmark.

The full Python suite passed against the installed candidate with 1,614 passed and 1 skipped in 1,030.61 seconds (exit 0). The correctness gate is complete. Reserve the proposed blocks and validate the updated ledger and both benchmark commands before invocation.

Prior keep/revert cycles on this ladder (last-board-context, scan-line start-reach, compact-maxscore-dedup, stack-score-spans, contiguous-trie-edges) failed the **joint** confidence gates or the full pytest metadata gate. This preregistration does **not** relax those gates. RESEARCH_LOG has **no** prior fused letter-extraction + premium-scoring span walk (one occupant lookup per square; `is_new` from that lookup rather than a second `new_squares` walk). This is **not** a repeat of **stack-score-spans** (that cycle replaced heap `Vec` span/face buffers with `[T; BOARD_SIZE]`; this cycle **retains** the heap `Vec` allocation strategy).

## Pre-edit verification (this session)

- `git diff --exit-code -- mitsake/scrabble_native/src/score.rs` exit **0** (empty content diff). Porcelain may still show ` M` from CRLF smudge; not a source-content mismatch.
- Working SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` size **12794** (LF). Matches freeze sidecar. `git hash-object` / `HEAD:mitsake/scrabble_native/src/score.rs` blob `24c078ae407abb454293e36448d1e35f7a4907a4`.
- Pinned baseline ZIP: `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-baseline.zip`, SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` size 1787406. Sidecar `BENCH-scan-line-start-reach-baseline.manifest.json`. Native source-input tree digest `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- All **21** freeze `native_source_inputs` hashes match **raw** working-tree bytes (no content mismatch). `score.rs` raw SHA-256 equals the sidecar (LF, size 12794).
- Dirty `search.rs` remains SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` size 476990 — byte-identical to freeze sidecar (not this cycle’s delta).
- HEAD `d4f07ba4`.

## Question and hypothesis

Can `mitsake/scrabble_native/src/score.rs` fuse each word-span traversal so letter extraction and premium-aware scoring share **one** occupant lookup per square (instead of repeated `occupant_at` plus a separate `score_word` pass that walks `new_squares`), raising legal-play throughput **and** lowering paired game wall time, while preserving scores, legality, metadata, bingo bonus, word ordering, and heap `Vec` span/face allocation?

I expect to observe: candidate/baseline legal-play geometric 95% CI lower **> 1.00** and game-wall geometric 95% CI upper **< 1.00**, with exact `outcome_a` / `spread_a` equality on 40/40 pairs. I would abandon the change if any preregistered gate fails (including missing metrics). Do not change criteria after seeing numbers.

## Source provenance (local)

This is a **local traversal fusion**, not a new scoring rule and not a stack-buffer encoding.

- Current main-axis walk in `placement_score_total` / `placement_scored_play`: for each square, `occupant_at` for gap check, `occupant_at` again for the face byte, then `score_word` looks up occupant a third time and scans `new_squares` (`placed`) with `.any` for premium eligibility.
- Cross words: `cross_span` looks up occupant while expanding, again for faces, then `score_word` repeats occupant + `is_new` walk.
- `occupant_at` already prefers the placement list, then the board cell. That preference **is** the new-versus-existing distinction; a second list walk is redundant when overlap is already rejected.
- Heap `Vec` for span and face buffers is **retained** (distinct from FAIL / REVERTED stack-score-spans).

No Appel–Jacobson uniqueness claim. No code copied from external engines. Do not change `movegen.rs`, `search.rs`, GADDAG, Python, or champion defaults. No unchecked `unsafe`.

## Current layout (working `score.rs` = baseline compile input)

Working-tree `mitsake/scrabble_native/src/score.rs` (pre-edit baseline):

- SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` (size **12794**).
- Baseline freeze sidecar same hash/size.
- HEAD `d4f07ba4`. Content-clean vs HEAD (`git diff --exit-code` 0).

## Call paths (do not change callers)

- **Paired throughput / max-score record:** `generate_plays_max_score` → default `scan_line` `record` → `placement_score_total`.
- **Game-wall / best-play / apply:** `placement_scored_play` (metadata `words`, `main_word`, origin from `span[0]`). Used from `movegen.rs` `track_best` / `track_all` / other scored modes, `gaddag.rs`, `game.rs`, and `lib.rs` Python scoring.

Do **not** change those callers. Expected **sole compile-input change** after implementation: `scrabble_native/src/score.rs`.

## Frozen comparison (baseline reuse; candidate zip **not** built this session)

- Baseline ZIP (reuse; not rebuilt): SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` (size 1787406). Native `.pyd` `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`, ABI `cp313-win_amd64`.
- Baseline source-input tree digest: `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- Candidate ZIP: **not created this session** (prereg + `score.rs` implementation + focused tests only).
- Identity: **current tested correctness-gate snapshot; baseline match identity unproven** vs the four-game `20298311`–`20298314` arm. Not promotion.

All 21 recorded compile inputs (baseline sidecar; after implementation only `score.rs` may differ):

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

- Proposed fresh **paired** block (keep/revert court): base seed `20298635`, **40** paired games (`20298635`–`20298674`); alternating starter; same seeds both isolated arms. **Not reserved this session.** Do not reuse `20298311`–`20298634`.
- Planned runner (after a later reservation **and** after the full cargo + pytest gate): `python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed 20298635 --games 40`. `--validate-only` is read-only. `--overwrite` does not reuse consumed/invoked-retired/retired seeds.
- Runner also runs 20 alternating movegen timing batches (3 warmup, 20 timed generations per arm) on the frozen after-one-greedy opening.
- Record paired movegen throughput, per-game outcomes/spreads/wall, 95% CIs, seed lifecycle, loaded module paths/native hashes, ZIP hashes, source-input deltas.
- **Internal frozen-heuristic pre-screen only.** Not Macondo. Not promotion. Not a champion/default change. Do not emit or use Win Rate vs Macondo.

### Supplemental root `benchmark.py` (descriptive only; not keep/revert)

User-required **literal** single-bundle root harness, **explicitly supplemental**. Register the planned command:

`python3 benchmarks/benchmark.py --base-seed 20298675 --games 40`

Windows execution may use `mitsake/.venv/Scripts/python.exe` for the **same** script and args.

- Proposed **40**-game block `20298675`–`20298714` (distinct from the paired block). **Not reserved this session.**
- Reports **standalone** `Moves/Sec` and heuristic `score_rate` / mean spread vs the **frozen heuristic**.
- **Non-comparative** to the pinned paired baseline zip. **Not** Macondo. **Not** a promotion criterion. **Not** a substitute for the paired bundle gate. Do **not** use its metrics as keep/revert.

## Dual reservation (required before either run; **not this session**)

Both exact ranges must be `RESERVED_NOT_INVOKED` in `docs/plan/benchmark-seeds.md` **before either** the paired match or the supplemental root run. They are **separate** 40-game blocks, fresh relative to consumed/retired `20298311`–`20298634`, and **must not overlap**. **This session does not write the ledger and does not invoke either block.** Reservation waits until the **full** cargo test suite and **full** pytest gate pass.

Next unused official seed until reservation: **20298635** (TASK.md / checkpoint only; not a lifecycle-table pointer).

## Preregistered gates (fixed; identical to contiguous-trie-edges / established paired court)

Keep **only** if **all** of the following hold. Otherwise **FAIL / REVERT** only this cycle’s `score.rs` change (no `git reset --hard`), and log the **exact** failed check. Do not change these criteria after seeing numbers.

| Check | Pass |
| --- | --- |
| Rust tests | Native crate tests complete (`cargo test` under `mitsake/scrabble_native` or the crate's documented equivalent). Environment/tooling failure is not keep. |
| Full pytest | `mitsake/.venv` `python -m pytest --tb=line --override-ini addopts= -q` exit 0 (`CONSTRAINTS.md`). |
| Source-input delta | Recorded hashes; **exactly** `scrabble_native/src/score.rs` differs; `movegen.rs`, `search.rs`, `trie.rs`, and every other compile input match the freeze sidecar (LF / git-normalized). Native-only attribution. |
| Non-native bundle | Byte-identical non-native zip members; native ABI equal. Native-only zip delta required. |
| Primary: legal-play throughput | Geometric candidate/baseline legal-play rate; paired 95% CI **lower bound > 1.00**. Missing metric = fail. |
| Guardrail: game wall | Geometric candidate/baseline game-wall ratio; paired 95% CI **upper bound < 1.00**. Missing metric = fail. |
| Correctness | Exact equality of `outcome_a` and `spread_a` on **40/40** pairs. Report score-rate and spread deltas and 95% CIs regardless. |

Inconclusive CI, any outcome/spread mismatch, non-native delta, ABI mismatch, or unproven source attribution → **FAIL / REVERT**.

Full `cargo test` and full pytest remain required. Native-only zip delta/ABI remains required.

## Implementation scope (`score.rs` only; after this prereg)

Fuse letter extraction and premium-aware scoring on each word span in **both** `placement_score_total` and `placement_scored_play`. One occupant lookup per square. New versus existing comes from that lookup (placement hit vs board cell), not a repeated `is_new` list walk. Keep `Vec` span/face allocation. Use supported board/tile encodings (`cell_letter` for board occupants; placed `(row, col, letter_idx, is_blank)` tuples). No `unsafe`. Keep existing span construction/validation (orientation, start/end expansion on **board** occupancy, gap rejection, overlap `board[cell] != 0`, trie legality, singleton cross = no cross-word).

Preserve:

- Numeric scores (letter premiums and word premiums **only** on newly placed squares; existing occupied premiums do not re-fire; blanks score 0 face; bingo `placed.len() == 7` → +50).
- Legality (`None` on occupied cells, gaps, main word length `< 2`, illegal main or cross words).
- Singleton cross: `start == end` still means **no** cross-word (`None` faces), not a one-letter dictionary check.
- `ScoredPlacement` fields: `score`, `main_word`, `words` (main first, then crosses in **placement order**), `row`/`col` from `span[0]`, `horizontal`, `placements` equal to input `placed` (same order).
- `beats_incumbent` / `tie_key_gt` inputs unchanged.

Focused synthetic tests **inside** `score.rs` only as needed: blanks; occupied premiums; crossing paths; `placement_score_total` vs `placement_scored_play.score` parity. Do **not** open or transmit NWL23 or other lexicon/game files.

Do **not** change movegen/search/Python or defaults.

## Unresolved assumptions (not hidden)

1. **Lookup share vs walk:** Fraction of `generate_plays_max_score` time spent in repeated `occupant_at` / `is_new` walks versus trie `walk` / `record` is **unmeasured**. Fusion may be a small slice of legal-play time.
2. **Python / search wall dominance:** Paired game wall includes Python orchestration, frozen-heuristic opponent, and native search (`search.rs` dirty vs HEAD but frozen as compile input). Prior cycles show legal-play throughput can rise while wall CI still includes 1, or vice versa.
3. **`placement_scored_play` String allocations** for `words` / `main_word` remain; this cycle does not claim those heap costs.
4. **Baseline match identity** vs four-game `20298311` arm remains **unproven**.
5. This preregistration was written before the candidate zip and matches existed; the result section below records the later frozen-bundle runs.
6. Seeds `20298635`–`20298674` (paired) and `20298675`–`20298714` (supplemental root) were reserved after the full correctness gate and are now consumed. Do not reuse them.

## Outer sidecar porcelain redaction (when a zip is later frozen)

`--validate-only` JSON seed overlap scanning tokenizes **every string** in experiment `*.json`, including `status_porcelain`. This preregistration filename does **not** contain an 8-digit seed token. Planned seeds live in this markdown and TASK/checkpoint text, **not** as a match invocation. Do not copy those tokens into experiment JSON porcelain without redaction.

## Status / results

**KEEP — all preregistered gates passed.** The final candidate changed only `score.rs` among the native compile inputs. Full Rust: **140 passed, 4 ignored**; release maturin build passed; full pytest: **1,614 passed, 1 skipped**. Candidate zip SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`; native extension SHA-256 `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`. All 148 non-native bundle files matched byte-for-byte; ABI `cp313-win_amd64` matched.

Paired frozen-heuristic pre-screen, 40 same-seed games (`20298635`–`20298674`): legal-play throughput **175,575.1284 → 187,270.5525 plays/s**, geometric candidate/baseline ratio **1.0736827**, 95% CI **[1.0049573, 1.1471079]** (gate passed). Game-wall geometric ratio **0.8931620**, 95% CI **[0.8753449, 0.9113418]** (gate passed); mean paired wall delta **−1.5344 s/game**, 95% CI **[−1.8674, −1.2014]**. Outcomes and spreads were exactly equal on **40/40** pairs. The baseline arm recorded 23 wins, 17 losses, and mean spread −2.35; this is only the frozen-heuristic reference arm.

Supplemental root `benchmark.py`, 40 games (`20298675`–`20298714`): **223,434.787 Moves/Sec**, `score_rate` **0.45** (18 wins, 22 losses), 95% CI **[0.2938610, 0.6061390]**, mean spread **−6.55**, 95% CI **[−33.6988, 20.5988]**. Descriptive frozen-heuristic result only; not a paired comparison, not Macondo, and not a promotion result. The freeze bundle's match identity versus the earlier four-game 20298311 arm remains unproven. The next unused official seed is **20298715**.

Artifacts: `BENCH-paired-prescreen-20298635.json`, `BENCH-paired-prescreen-20298635_40games_baseline.json`, `BENCH-paired-prescreen-20298635_40games_candidate.json`, `BENCH-root-harness-20298675.json`, and `BENCH-champion_vs_heuristic_20298675_40games.json`.
