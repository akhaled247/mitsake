# M592 preregistration: independent 20-pair E4+S8 exploration confirmation

**Date:** 2026-11-13. **Class:** exploration confirmation, maximum four hours total. It cannot clear rung 13 or change the champion.

## Hypothesis

The fixed opt-in E4+S8 root pool (`equity4_score8`) improves Mitsake's spread over the existing E12+S12 `equity_score_union` at equal 1200ms per-decision budgets against pinned NWL23 Macondo simming. M591 is a five-pair discovery screen only and is excluded from this confirmation. No tuning or candidate changes will use M592 outcomes.

## Treatment, control, and compute

Run 20 paired games per arm on fresh seeds 20270188?20270207. Each pair uses the same seed in control and treatment. Control and treatment differ only in candidate-pool value. Both use pinned Macondo v0.13.9 SIMMING_BOT, one thread, 24s helper cap, 8 requested trials, depth 2, 12 configured candidates, 1200ms rollout and total decision caps, 400ms reserve, cooperative movegen deadline, warmup, max-score reply evaluation, legacy utility, and EX-182 endgame options. This is a matched equal-clock exploration comparison; reserve/cooperative deadline handling means it is not the frozen official EX-182 promotion court.

The exact commands, environment, source/helper hashes, analysis code hash, and integrity gates are in `M-592_implementation_freeze.json`. Run control then treatment sequentially. Combined wall cap is four hours; stop/retire if exceeded. No retry/replacement seeds.

## Primary outcome and gate

Primary metric: per-seed treatment-minus-control `spread_search`. The frozen analyzer computes the mean paired delta and a two-sided 95% percentile interval from 20,000 paired-seed bootstrap resamples (PCG64 seed 592). The exploratory-confirmation signal passes only if mean delta >0 and CI lower >0. This supports relative improvement on this opponent/configuration only; it is not a rung clear. Report per-arm absolute mean spread and its panel 95% CI, W/D/L, score rate, actual completed trials, decision-weighted time, and total wall time.

Integrity gate: 20 terminal games per arm; exact seed sets; zero truncations, helper failures, illegal actions, and >1200ms Mitsake decisions; frozen hashes match; all games end by playout; both arms use the frozen configuration. Any failure prohibits strength comparison and retires all 20 paired seeds.

## Falsification and interpretation

The hypothesis is not confirmed if the primary gate fails. If the CI upper bound is below zero, classify evidence against the treatment at this budget. Otherwise classify as inconclusive. Regardless of result, this experiment cannot clear rung 13. A positive result only justifies a separately frozen promotion test on exact EX-182, whose gate remains mean spread >=+8 and 95% CI lower >0. Do not alter thresholds or analyze interim results.

## Reproduction

Preregistered analyzer: `mitsake/scripts/m592_e4s8_confirmation_analysis.py`. Frozen paired commands and source hash list are in `M-592_implementation_freeze.json`.
