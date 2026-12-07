---
title: Last-board context 20298315 keep FAIL / REVERTED
audience: agent
agent_load: default
---

# 2026-12-06 last-board movegen context — FAIL / REVERTED

## Decision

Keep **FAIL**. Reverted **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No commit. **No champion/default change.** Not Macondo; not promotion. **No match currently running.**

## Hashes (exact)

| Object | SHA-256 / rev |
| --- | --- |
| HEAD | `d4f07ba4` / `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |
| Baseline zip | `84e6662e94be9f9ced40c4e7df2c257cdeb31cb9afb8eb359aa50a320e48e2fc` |
| Candidate zip | `194d21f88f405dde2366c46423ff9d5b6029bb5780cbd871cc53b82519ed6433` |
| Baseline native `.pyd` | `5a90e8154fea8f196fb13dd072cacb81a47369a1d3d98300e80492f9598703c3` |
| Candidate native `.pyd` | `2f69c6f4c0f3275c72e3285d82c495414993c0ff3b177d06348f8f394fc3e255` |
| NWL23 lexicon (not copied) | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |
| Run-time `patch_sha256` (dirty tree at match) | `bb02a3326276c43258879a35e76b163d539d1dd8a8b51489700bf7e342a4d44e` |

## Artifacts

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-last-board-context-20298315-preregistration.md`
- Summary: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298315.json`
- Results: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298315_results.md`
- Baseline panel: `…/BENCH-paired-prescreen-20298315_40games_baseline.json`
- Candidate panel: `…/BENCH-paired-prescreen-20298315_40games_candidate.json`
- Baseline zip: `…/BENCH-root-harness-20298311-engine-snapshot.zip`
- Candidate zip: `…/BENCH-last-board-context-candidate.zip`

## Metrics (40 paired heuristic games)

- Outcomes/spreads identical **40/40**; both **22-0-18**; `score_rate` **0.55** (95% CI **[0.394, 0.706]**); mean spread **+15.725** (95% CI **[−17.805, +49.255]**).
- Movegen **209550.38 → 213492.03** legal plays/s; geometric ratio **1.02015**, 95% CI **[0.98867, 1.05262]** inconclusive (need lower > 1).
- Geometric game-wall ratio **1.00755**, 95% CI **[1.00091, 1.01424]** regressed (need upper < 1).

## Tests (before benchmark)

- Full Mitsake pytest: **1592 passed / 1 skipped**.
- Focused Rust: **2+2 passed**.
- Supplemental `cargo test`: failed (Python embedded runtime missing encodings — environment; not attributed to candidate).

## Seeds

`20298315–20298354` **CONSUMED**. Next unused official seed **20298355**. Require a **fresh prereg** before any later reserve. Ledger not edited this session.

Dirty tree otherwise preserved. Paired pre-screen terminal `856135` status **succeeded**; no further match running.

## Post-run provenance correction

Both bundles have identical 148 non-native members and differ only in native .pyd; both recorded the same pre-existing dirty search.rs hash 6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d; candidate engine porcelain additionally lists movegen.rs; but candidate inner MANIFEST.json is byte-identical to baseline and still names baseline native SHA 5a90e815..., with no compile-input hash for movegen.rs, so causal attribution to last-board-only is UNPROVEN. Keep FAIL / REVERTED and retain all metrics as descriptive for binary pair 5a90... vs 2f69.... No seed reuse.
