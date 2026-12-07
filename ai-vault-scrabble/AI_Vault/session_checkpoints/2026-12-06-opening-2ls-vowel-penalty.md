---
title: Opening 2LS vowel penalty FAIL / REVERTED
audience: agent
agent_load: default
date: 2026-12-06
---

# Opening 2LS vowel penalty (FAIL / REVERTED)

## Decision

Candidate **reverted; no promotion**. Preregistered gates required `score_rate` mean >0 and CI lower >0, wall geomean ≤1, and throughput point ratio ≥1. Primary outcome was slightly negative/inconclusive and wall ratio exceeded 1; throughput point gain was uncertain.

## Paired court (CONSUMED)

- Artifact: `AI_Vault/experiments/BENCH-paired-prescreen-20298815.json` (40 pairs)
- Baseline zip: `BENCH-fused-word-score-candidate.zip`
- Candidate zip: `BENCH-opening-2ls-native-only-candidate.zip` (retained)
- Candidate env flag only on candidate workers
- `score_rate_delta` mean **-0.0125**; 95% CI **[-0.10473394064050535, 0.07973394064050536]**
- Spread delta **-4.1**; 95% CI **[-18.574606415916502, 10.374606415916503]**
- Wall geomean ratio **1.0894729537793095**; 95% CI **[0.9821804407449493, 1.208486004991458]** FAIL ≤1
- Moves/Sec **210714.25133894134 → 219571.8325727131**; ratio **1.03823066267776**; CI **[0.9569619430865184, 1.126401020136332]**; arithmetic delta CI **[-9846.933517475225, 27562.09598501878]**

## Descriptive root (not court)

`BENCH-root-harness-20298855.json`: **281680.3690797408** legal plays/s; 25-0-15; `score_rate` **0.625**, CI **[0.47305745012821965, 0.7769425498717804]**; mean spread **13.475**, CI **[-18.590853392986638, 45.54085339298664]**. No paired baseline. No Macondo claim.

## Tests before measurement

Full Rust **146 passed / 4 ignored**; release maturin passed; full pytest **1625 passed / 1 skipped** after TASK seed pointer update (first pytest had one stale seed-pointer assertion).

## Revert (this session)

Removed only `OPENING_2LS_VOWEL_PENALTY` / `opening_2ls_vowel_placement_adjustment` / env opt-in from `mitsake/scrabble_native/src/evaluate.rs` and its added tests; removed only `--candidate-opening-2ls-vowel-penalty` plumbing from `benchmarks/paired_engine_benchmark.py` and its tests. Unrelated dirty/untracked work preserved. No `git reset`, checkout, stage, or commit. No new match or seed reuse.

Seeds **20298815–20298854** and **20298855–20298894** `CONSUMED`. **20298715–20298794** remain `RETIRED`. Next unused official seed **20298895**. Next task: identify a new pinned-source gap outside closed routes.
