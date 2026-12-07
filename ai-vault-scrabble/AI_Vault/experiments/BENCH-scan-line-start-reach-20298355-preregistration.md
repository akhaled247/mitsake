# Paired native pre-screen: rack-bounded move-generation starts

## Question and hypothesis

Can `scan_line` skip a trie walk when the current rack cannot place a tile on any anchor reachable from that start, increasing legal-play generation throughput and reducing paired game wall time without changing results?

For each left-open start, count empty squares up to the next anchor; occupied through-tiles cost no rack tiles. If the next anchor requires more empty-square placements than the rack contains, the walk cannot cover an anchor and is unnecessary. Check the anchor before rejecting at the rack boundary to preserve a hook on the last available tile. This is a necessary-condition prune only; it does not alter trie traversal, score calculation, or play recording.

## Source provenance

This is a local bound derived from Appel and Jacobson's anchor/left-part move-generation method: they define an anchor as the leftmost newly covered square adjacent to an existing tile and bound the left part by non-anchor squares before it. See *The World's Fastest Scrabble Program*, Communications of the ACM 31(5), 1988, section 3.3.1, especially the left-part limit, in the [author-hosted paper](https://users.cs.northwestern.edu/~robby/uc-courses/22001-2008-winter/worlds-fastest-scrabble-appel-jacobson.pdf). No code is copied.

## Frozen comparison

- Baseline ZIP: `BENCH-scan-line-start-reach-baseline.zip`, SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`.
- Baseline native `.pyd`: SHA-256 `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f`, ABI `cp313-win_amd64`.
- Baseline source-input tree digest: `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`; all 21 input hashes are in the baseline `.manifest.json`. `movegen.rs` is restored to HEAD hash `84dde272df77c1f4fae227e19ae0e0537b9c4053d7497c82af522d87b9c29205`; every source mtime precedes the native build mtime.
- Candidate ZIP: `BENCH-scan-line-start-reach-candidate.zip`, SHA-256 `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a` (post-PDB-substitution). Native `.pyd` SHA-256 `d6e76b65d963f3f1f63cdbebd901af7ba622024c8c5818e371176f4300fe74dc`, ABI `cp313-win_amd64`. Source-input tree digest `ebf5cfed9e7eb784a148e4cc80afadcd3a3f163b23cd930563b946928abc9c7f`; the only compile-input change is `scrabble_native/src/movegen.rs` (`909e778ff95efec05b7b0cfe6d2fb1c48d2c55dfc48f2aa691869359285734e8`).
- Baseline-PDB substitution (debug sidecar only; match legs load the `.pyd`): candidate ZIP member `scrabble_native/scrabble_native.pdb` was replaced with the exact baseline ZIP member bytes. Substituted PDB SHA-256 `71b828a70c9081f6da7d54a376f7b102f8e2bc9d1e0e3b0cc6b0ed96fe1fa495` (same as baseline). Replaced candidate PDB SHA-256 `f7619b9b64b2cf3551af076f75e5a6e810fc530774f2b2cd1327b3b451143537`. Prior candidate ZIP SHA-256 `ba3f778d4216e1a6205ac2e8f4f39dff1440fd3b17a701d4630b048aed5f1804`. Candidate `.pyd` and Rust-input hashes were not changed by the copy. Recorded in candidate sidecar `debug_pdb_substitution`.
- Both bundles must be ABI-identical and have byte-identical non-native members after that PDB copy. Each outer sidecar must record all Rust build-input hashes; the only source-input changes must be this preregistered `movegen.rs` change.
- Local Windows host, CPython 3.13 amd64, local NWL23, Rust/native, WESPA double, frozen heuristic, depth-1 search with 6 candidates x 4 trials, max-score reply evaluation, legacy rollout. Baseline/candidate use identical settings and serial arm order.

## Protocol

- Fresh block: base seed `20298355`, 40 paired games; alternating starter schedule and identical seeds in both arms.
- Paired runner also performs 20 alternating movegen timing batches, each with 3 warmups and 20 measured generations per arm on the frozen after-one-greedy opening.
- Record paired movegen throughput, per-game outcomes/spreads/wall time, 95% CIs, seed lifecycle, loaded module paths/native hashes, ZIP hashes, and source-input deltas.
- This is an internal heuristic pre-screen, not a Macondo comparison or promotion study. Game wall time includes runner/heuristic overhead and is only a proxy for total engine thinking time.

## Outcomes and decision

Primary performance endpoint: geometric candidate/baseline legal-play generation rate; require paired 95% CI lower bound **> 1.00**.

End-to-end guardrail: geometric paired game-wall ratio; require paired 95% CI upper bound **< 1.00**.

Correctness/strength guardrail: require exact equality of `outcome_a` and `spread_a` on all 40 pairs. Report score-rate and spread deltas and their 95% CIs regardless.

Keep only if the full Mitsake test gate passes, source attribution is recorded and shows only this intended Rust-source delta, the movegen-rate criterion passes, the game-wall criterion passes, and paired outcomes/spreads are identical. Otherwise revert only this cycle's native source change and record the exact failure. No champion/default change follows from this screen.

## Implementation scope

One local reachability check in the `scan_line` start loop in `mitsake/scrabble_native/src/movegen.rs`. Preserve left-neighbor/play-through handling and all current deduplication. Cover empty-board center hooks, short racks, blanks, occupied through-tiles, and board edges in focused Rust parity/node-count tests. Do not alter context caches, cross-mask construction, search allocation, GADDAG representation, or default settings.

## Reservation status

Block `20298355`–`20298394` is **CONSUMED** in `docs/plan/benchmark-seeds.md`. Do not reuse. Next unused official seed **20298395** (fresh preregistration required before any later `RESERVED_NOT_INVOKED`). `--overwrite` does not revive this block.

## Status / results

**FAIL / REVERTED.** The hypothesis was **not confirmed** at the preregistered confidence. This is **not** a claim of a measured legal-play throughput regression.

Paired harness `benchmarks/paired_engine_benchmark.py --base-seed 20298355 --games 40` completed both arms. Not Macondo; not promotion.

| Check | Result |
| --- | --- |
| Primary: movegen geometric candidate/baseline | **1.03365**, 95% CI **[0.98416, 1.08563]** — **FAIL** (need lower bound **> 1.00**) |
| Guardrail: geometric game-wall ratio | **0.99008**, 95% CI **[0.98170, 0.99853]** — **PASS** (upper **< 1.00**; wall improved) |
| Outcomes/`spread_a` equality | **40/40** exact |
| Heuristic mean spread (both arms) | **+6.7**, 95% CI **[−21.3, +34.7]**; `score_rate` **0.60** (24-0-16); deltas **0** |
| Legal-play rate | **210233.77 → 217014.09** plays/s (point estimate higher; CI includes 1) |

Keep failed on the **primary throughput** criterion even though game-wall improved and play results matched. Restored **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No commit. No champion/default change. Bundles and JSON retained. No match currently running.

Summary: `experiments/BENCH-paired-prescreen-20298355.json`. Panels: `…_40games_baseline.json`, `…_40games_candidate.json`. Checkpoint: `session_checkpoints/2026-12-06-scan-line-start-reach-keep-fail-reverted.md`.

## Outer sidecar porcelain redaction

`--validate-only` JSON seed overlap scanning is not limited to seed-named keys: it tokenizes every string in experiment `*.json`, including `status_porcelain`. At snapshot time that git dump listed this untracked preregistration filename, which is not a match invocation.

Both outer sidecars (`BENCH-scan-line-start-reach-baseline.manifest.json`, `BENCH-scan-line-start-reach-candidate.manifest.json`) therefore replace that one porcelain path fragment with `BENCH-scan-line-start-reach-<REDACTED_RESERVED_BASE_SEED>-preregistration.md` and record `status_porcelain_normalization`. The original fragment is kept in `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-06-scan-line-start-reach-seed-reserved.md`. Frozen ZIP bytes, inner bundle hashes, seed ledger, and harness are unchanged. Do not copy the 8-digit token back into experiment JSON.
