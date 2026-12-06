---
title: Fused word-score paired and supplemental benchmark results
audience: agent
agent_load: default
date: 2026-12-06
---

# Fused word-score: keep gate passed

## Correctness gate

- Rust `cargo test`: **140 passed, 4 ignored**.
- Release `maturin develop --release`: passed.
- Full Mitsake pytest: **1,614 passed, 1 skipped**.
- Candidate ZIP SHA-256: `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce`.
- Candidate native extension SHA-256: `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`.
- 148 non-native ZIP members match the frozen baseline byte-for-byte; ABI is `cp313-win_amd64`; only compile input changed is `scrabble_native/src/score.rs`.

## Paired keep/revert court

Command used the pinned baseline/candidate bundles on 40 paired seeds `20298635`–`20298674` against the internal frozen heuristic.

- Legal plays/sec: **175,575.1284 → 187,270.5525**.
- Geometric ratio: **1.0736827**, 95% CI **[1.0049573, 1.1471079]**; preregistered lower-bound gate passed.
- Game-wall geometric ratio: **0.8931620**, 95% CI **[0.8753449, 0.9113418]**; preregistered upper-bound gate passed.
- Mean paired game-wall delta: **−1.5344 s/game**, 95% CI **[−1.8674, −1.2014]**.
- Outcome and spread exactly match on **40/40** pairs.
- Internal frozen-heuristic comparison only; not Macondo, not promotion, and not a claim of established-opponent win-rate.

## Supplemental root harness

`benchmark.py` ran 40 games on `20298675`–`20298714`: **223,434.787 Moves/Sec**, `score_rate` **0.45** (18 wins, 22 losses), 95% CI **[0.2938610, 0.6061390]**, mean spread **−6.55**, 95% CI **[−33.6988, 20.5988]**. This standalone frozen-heuristic result is descriptive only and does not affect the paired keep decision.

The next unused official seed is **20298715**. No default or champion promotion changed. The frozen baseline's identity versus the earlier four-game 20298311 arm remains unproven.
