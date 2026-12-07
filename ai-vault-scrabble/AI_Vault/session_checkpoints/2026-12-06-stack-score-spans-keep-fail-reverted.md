---
title: Stack-score-spans 20298475 keep FAIL / REVERTED
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans — FAIL / REVERTED

## Decision

Keep **FAIL**. Preregistered primary legal-play geometric CI lower bound is not **> 1.00** (CI includes 1). Game-wall geometric CI **did** pass (upper **< 1.00**). Throughput improvement was **not confirmed**. **Do not** claim a measured throughput regression. Reverted **only** `mitsake/scrabble_native/src/score.rs` from HEAD. No `git reset --hard`. No commit. **No champion/default change.** Not Macondo; not promotion. **No match currently running.**

`git diff -- mitsake/scrabble_native/src/score.rs` before restore was this cycle only: heap `Vec` span/face/cross-word buffers in `cross_span`, `placement_score_total`, and `placement_scored_play` replaced with `[T; BOARD_SIZE]` plus lengths/slices (working SHA-256 `fcb7d49ad19bcde39defa12b0f59d86d10ef80dd6b332c0a07643c28fdaeb9fd`). Pre-existing dirty `search.rs` left in place. Bundles and result JSON retained.

## Hashes (exact)

| Object | SHA-256 / rev |
| --- | --- |
| HEAD | `d4f07ba4` / `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |
| Baseline zip | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` |
| Candidate zip | `9b2cf028d086ea12c1519dd2800ac5410955579eb2363d97d054ce441c0d06c3` |
| Baseline native `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` |
| Candidate native `.pyd` | `5f6e2c6d7c046173c2feb61da81dd45fd9d95d9ab29662bde80552a6c5750d95` |
| NWL23 lexicon (not copied) | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |
| Run-time `patch_sha256` (dirty tree at paired match) | `40f80ba2aa32cd620ed46fc32f9ce056df317cdd2e6e7a8ebf4c3c8f1aba07ea` |

Post-restore: `mitsake/scrabble_native/src/score.rs` git blob matches `HEAD` (`24c078ae407abb454293e36448d1e35f7a4907a4`). HEAD blob SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6`. `git diff --exit-code -- mitsake/scrabble_native/src/score.rs` exit **0**. Working-tree bytes may be CRLF-smudged by Windows `core.autocrlf`; git content matches HEAD.

## Tests (recorded this cycle; not re-run at closeout)

- Full Rust `cargo test`: **139 passed, 4 ignored**
- Full Mitsake pytest: **1606 passed, 1 skipped**
- Release `maturin develop --release`: passed

## Artifacts

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-2026-12-06-20298475-preregistration.md`
- Summary: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298475.json`
- Baseline panel: `…/BENCH-paired-prescreen-20298475_40games_baseline.json`
- Candidate panel: `…/BENCH-paired-prescreen-20298475_40games_candidate.json`
- Baseline zip: `…/BENCH-scan-line-start-reach-baseline.zip`
- Candidate zip: `…/BENCH-stack-score-spans-candidate.zip`
- Candidate manifest: `…/BENCH-stack-score-spans-candidate.manifest.json`
- Root descriptive: `…/BENCH-root-harness-20298515.json`
- Root games: `…/BENCH-champion_vs_heuristic_20298515_40games.json`

## Metrics (40 paired heuristic games)

- Outcomes/spreads identical **40/40**; both **20-0-20**; `score_rate` **0.50**; mean spread **+16.575** (95% CI **[−19.2484, +52.3984]**).
- Movegen **169786.9722 → 181037.4221** legal plays/s; geometric ratio **1.0685684**, 95% CI **[0.9720569, 1.1746622]** — primary criterion **FAIL** (need lower **> 1.00**; CI includes 1).
- Geometric game-wall ratio **0.9891409**, 95% CI **[0.9797852, 0.9985859]** — guardrail **PASS** (need upper **< 1.00**).

## Supplemental root (not keep/revert)

`benchmarks/benchmark.py --base-seed 20298515 --games 40` exit **0**. Moves/Sec **247339.2753**; `score_rate` **0.525** (21-0-19), 95% CI **[0.3682707, 0.6817293]**; mean spread **+0.175**, 95% CI **[−32.7560, +33.1060]**. Descriptive frozen-heuristic only; **not** comparable to the paired native ratio; **not** Macondo; **not** a gate override.

## Seeds

`20298475–20298514` **CONSUMED**. `20298515–20298554` **CONSUMED**. Next unused official seed **20298555** (not a ledger-table pointer). Ledger rows already **CONSUMED**; not rewritten this closeout. Do **not** reuse either range.

Dirty tree otherwise preserved. No further match running.
