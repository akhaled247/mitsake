---
title: Scan-line start-reach 20298355 keep FAIL / REVERTED
audience: agent
agent_load: default
---

# 2026-12-06 scan-line start-reach — FAIL / REVERTED

## Decision

Keep **FAIL**. Hypothesis **not confirmed** at the preregistered confidence (primary movegen geometric CI lower bound is not **> 1.00**). **Do not** claim a measured legal-play throughput regression. Game-wall **did** meet its guardrail (improved). Reverted **only** `mitsake/scrabble_native/src/movegen.rs` from HEAD. No `git reset --hard`. No commit. **No champion/default change.** Not Macondo; not promotion. **No match currently running.**

`git diff -- mitsake/scrabble_native/src/movegen.rs` before restore was this cycle only: empty-prefix start-reach prune, unpruned-start test flag, and `scan_line_start_reachability_tests`. Unrelated dirty files left in place. Bundles and result JSON retained.

## Hashes (exact)

| Object | SHA-256 / rev |
| --- | --- |
| HEAD | `d4f07ba4` / `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |
| Baseline zip | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` |
| Candidate zip | `72473c4d1710403742490b84981f12fa316af8d487d2462c0c895514fff15f2a` |
| Baseline native `.pyd` | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` |
| Candidate native `.pyd` | `d6e76b65d963f3f1f63cdbebd901af7ba622024c8c5818e371176f4300fe74dc` |
| NWL23 lexicon (not copied) | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |
| Run-time `patch_sha256` (dirty tree at match) | `05c9e2666963ef8558091d097036443398d0f2b1c5783ce8f6ed4fa7a2502551` |

Post-restore: `mitsake/scrabble_native/src/movegen.rs` blob matches `HEAD` (`888864e878a6e096b059a5e1c29b50ecef1e7545`).

## Artifacts

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-scan-line-start-reach-20298355-preregistration.md`
- Summary: `ai-vault-scrabble/AI_Vault/experiments/BENCH-paired-prescreen-20298355.json`
- Baseline panel: `…/BENCH-paired-prescreen-20298355_40games_baseline.json`
- Candidate panel: `…/BENCH-paired-prescreen-20298355_40games_candidate.json`
- Baseline zip: `…/BENCH-scan-line-start-reach-baseline.zip`
- Candidate zip: `…/BENCH-scan-line-start-reach-candidate.zip`

## Metrics (40 paired heuristic games)

- Outcomes/spreads identical **40/40**; both **24-0-16**; `score_rate` **0.60** (95% CI **[0.446, 0.754]**); mean spread **+6.7** (95% CI **[−21.3, +34.7]**).
- Movegen **210233.77 → 217014.09** legal plays/s; geometric ratio **1.03365**, 95% CI **[0.98416, 1.08563]** — primary criterion **FAIL** (need lower **> 1.00**).
- Geometric game-wall ratio **0.99008**, 95% CI **[0.98170, 0.99853]** — guardrail **PASS** (need upper **< 1.00**). Wall improved; throughput promotion criterion failed.

## Seeds

`20298355–20298394` **CONSUMED**. Next unused official seed **20298395**. Require a **fresh prereg** before any later reserve. Ledger row already **CONSUMED**; not rewritten this closeout.

Dirty tree otherwise preserved. No further match running.
