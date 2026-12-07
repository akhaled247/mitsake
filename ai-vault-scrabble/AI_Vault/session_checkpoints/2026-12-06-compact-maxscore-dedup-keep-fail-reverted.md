---
title: Compact-maxscore-dedup 20298395 keep FAIL / REVERTED
audience: agent
agent_load: default
---

# 2026-12-06 compact-maxscore-dedup — FAIL / REVERTED

## Decision

Keep **FAIL**. Preregistered game-wall geometric CI upper bound is not **< 1.00** (CI includes 1). Legal-play throughput CI **did** pass. Wall-time improvement was **not confirmed**. **Do not** claim a measured wall regression. Reverted **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No commit. **No champion/default change.** Not Macondo; not promotion. **No match currently running.**

`git diff -- mitsake/scrabble_native/src/movegen.rs` before restore was this cycle only: rename `softmax_seen` → `compact_seen`; max-score terminal `record` uses `compact_placement_key` + `HashSet<u128>`; eight-tile truncation assertion; `compact_maxscore_dedup_tests`. Unrelated dirty files left in place. Bundles and result JSON retained.

## Hashes (exact)

| Object | SHA-256 / rev |
| --- | --- |
| HEAD | `d4f07ba4` / `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |
| Baseline zip | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` |
| Candidate zip | `9e861eba04752429e90e1b462ba37997e3f6a2ec8ac7a65d4e6ead6b7b42f950` |
| Baseline native `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` |
| Candidate native `.pyd` | `b6317c69f865b00e98602a532ddd6c932c28dd63d4204c0c4d9f1cc25700a71b` |
| NWL23 lexicon (not copied) | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |
| Run-time `patch_sha256` (dirty tree at paired match) | `44fafc830d46f70551a436f26983897237b4bbd078c10e82cab2c0e193b6cff2` |

Post-restore: `mitsake/scrabble_native/src/movegen.rs` blob matches `HEAD` (`888864e878a6e096b059a5e1c29b50ecef1e7545`). `git diff --exit-code -- mitsake/scrabble_native/src/movegen.rs` exit **0**.

## Tests (recorded this cycle; not re-run at closeout)

- Full Rust `cargo test`: **135 passed, 4 ignored**
- Full Mitsake pytest: **1606 passed, 1 skipped**
- Release `maturin develop --release`: passed

## Artifacts

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-compact-maxscore-dedup-2026-12-06-20298395-preregistration.md`
- Summary: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298395.json`
- Baseline panel: `…/BENCH-paired-prescreen-20298395_40games_baseline.json`
- Candidate panel: `…/BENCH-paired-prescreen-20298395_40games_candidate.json`
- Results md: `…/BENCH-paired-prescreen-20298395_results.md`
- Baseline zip: `…/BENCH-scan-line-start-reach-baseline.zip`
- Candidate zip: `…/BENCH-compact-maxscore-dedup-candidate.zip`
- Root descriptive: `…/BENCH-root-harness-20298435.json`
- Root games: `…/BENCH-champion_vs_heuristic_20298435_40games.json`

## Metrics (40 paired heuristic games)

- Outcomes/spreads identical **40/40**; both **16-0-24**; `score_rate` **0.40**; mean spread **−15.75** (95% CI **[−48.61, +17.11]**).
- Movegen **210480.4028 → 225942.6372** legal plays/s; geometric ratio **1.0726034**, 95% CI **[1.0336313, 1.1130448]** — primary criterion **PASS** (need lower **> 1.00**).
- Geometric game-wall ratio **0.9965065**, 95% CI **[0.9895547, 1.0035072]** — guardrail **FAIL** (need upper **< 1.00**; CI includes 1).

## Supplemental root (not keep/revert)

`benchmarks/benchmark.py --base-seed 20298435 --games 40` exit **0**. Moves/Sec **319955.8682**; `score_rate` **0.55** (22-0-18), 95% CI **[0.3938610, 0.7061390]**; mean spread **+2.425**, 95% CI **[−26.3767, +31.2267]**. Descriptive frozen-heuristic only; **not** comparable to the paired native ratio; **not** Macondo; **not** a gate override.

## Seeds

`20298395–20298434` **CONSUMED**. `20298435–20298474` **CONSUMED**. Next unused official seed **20298475** (not a ledger-table pointer). Ledger rows already **CONSUMED**; not rewritten this closeout.

Dirty tree otherwise preserved. No further match running.
