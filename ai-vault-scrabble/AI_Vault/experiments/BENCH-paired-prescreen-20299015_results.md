---
title: Paired native pre-screen results — lane-anchor-mask 20299015
audience: agent
agent_load: optional
date: 2026-12-07
---

# Lane-anchor-mask paired pre-screen `20299015`–`20299054`

Command (repo root, exact preregistration):

```
mitsake/.venv/Scripts/python.exe benchmarks/paired_engine_benchmark.py --baseline-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-lane-anchor-mask-baseline.zip --candidate-bundle ai-vault-scrabble/AI_Vault/experiments/BENCH-lane-anchor-mask-candidate.zip --base-seed 20299015 --games 40
```

Process exit **0**. Wall **1240686 ms**. Seed row **CONSUMED**. No Macondo. No root harness. No extra seed.

Python stdout (piped; JSON trailer only):

```json
{
  "screen_kind": "internal_heuristic_pre_screen",
  "Moves/Sec baseline": 211408.20473864945,
  "Moves/Sec candidate": 238629.30384667465,
  "Moves/Sec candidate/baseline": 1.129256518563157,
  "Moves/Sec candidate/baseline ci95": [
    1.0471384355392526,
    1.2178144182633044
  ],
  "Moves/Sec arithmetic_delta": {
    "mean": 27221.099108025206,
    "se": 7442.630883082037,
    "ci95": [
      11643.58672251023,
      42798.611493540186
    ],
    "n": 20,
    "t_critical": 2.09301154796276
  },
  "Moves/Sec batch_count": 20,
  "paired_score_rate_delta": {
    "mean": 0.0,
    "se": 0.0,
    "ci95": [0.0, 0.0],
    "n": 40,
    "t_critical": 2.0226902246482394
  },
  "paired_spread_delta": {
    "mean": 0.0,
    "se": 0.0,
    "ci95": [0.0, 0.0],
    "n": 40,
    "t_critical": 2.0226902246482394
  },
  "Win Rate vs. Baseline/Macondo": "skipped: this is an internal frozen-heuristic pre-screen; Macondo was not invoked; do not treat any field as Win Rate vs Macondo",
  "artifact_path": "C:\\GitHub\\scrabble\\ai-vault-scrabble\\AI_Vault\\experiments\\BENCH-paired-prescreen-20299015.json"
}
```

JSON: `experiments/BENCH-paired-prescreen-20299015.json`  
Arms: `..._40games_baseline.json`, `..._40games_candidate.json`  
Stdout capture: `..._20299015_stdout.txt`

## Per-arm (identical)

| Arm | W-L-D | score_rate | 95% CI | mean spread | 95% CI | total wall s |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 29-11-0 | 0.725 | [0.5848609664727606, 0.8651390335272393] | 24.075 | [-7.471055428572427, 55.621055428572426] | 508.06466780020855 |
| candidate | 29-11-0 | 0.725 | [0.5848609664727606, 0.8651390335272393] | 24.075 | [-7.471055428572427, 55.621055428572426] | 500.09104699996533 |

Outcomes and spreads matched **40/40**. Truncated games **0**. All 20 movegen batches finished; legal-play count **406** both arms every batch.

## Paired deltas (candidate − baseline)

- score_rate / outcome / spread: mean **0.0**, 95% CI **[0.0, 0.0]**
- wall delta mean **-0.19934052000608063** s, 95% CI **[-0.2941490399450738, -0.10453200006708747]**
- wall geometric ratio **0.9825492742032246**, 95% CI **[0.9740155764408098, 0.9911577387345307]** (upper bound **< 1**)
- legal-plays/s geometric ratio **1.129256518563157**, 95% CI **[1.0471384355392526, 1.2178144182633044]** (lower bound **> 1**); n=20 batches

Prereg keep checks 2–5 on this run: **met**. Internal frozen-heuristic court only. No champion/default promotion. Supplemental root `20299055`–`20299094` still `RESERVED_NOT_INVOKED`.
