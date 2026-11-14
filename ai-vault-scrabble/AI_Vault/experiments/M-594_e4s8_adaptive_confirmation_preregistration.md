# M594 preregistration: 20-pair E4+S8 adaptive-budget exploration confirmation

**Date:** 2026-11-13. **Class:** independent exploration confirmation, 4-hour combined cap. This cannot clear rung 13.

## Hypothesis and basis

M593 verified that candidate-aware trial allocation preserves the E4+S8 candidate set and increases completed full depth-2 work by 21.16% over fixed eight trials/root under the same clock. Its five-game score results are not strength evidence. M594 tests whether the adaptive package improves competitive spread on independent fresh games. No parameter tuning will use this seed block.

## Arms and fair budget

Twenty paired NWL23 seeds 20270213?20270232, three arms, 20 games per arm. Control is current `equity_score_union`; fixed treatment is `equity4_score8`; adaptive treatment is `equity4_score8_budget96`. All use pinned Macondo v0.13.9 SIMMING_BOT, one thread, 24s helper cap, depth 2, eight base trials, 12 configured candidates, 1200ms rollout and total decision caps, 400ms reserve, cooperative movegen, warmup, max-score reply evaluation, legacy utility, and EX-182 endgame settings. Only candidate-pool/trial-allocation mode differs. Same seeds across all three arms; sequential execution; no retries/replacements. Four-hour combined wall cap.

This is a matched equal-clock exploration comparison; reserve/cooperative settings make it different from the official EX-182 promotion court. The adaptive root-trial target is `ceil(96/N)` for N E4+S8 roots and does not exceed the 1200ms decision ceiling.

## Primary metric and gates

Primary: per-seed adaptive-minus-control `spread_search`; mean paired delta and 95% percentile interval from 20,000 paired-seed bootstrap resamples, PCG64 seed 594. Relative improvement is confirmed only if mean >0 and the lower CI bound >0. Secondary: adaptive-minus-fixed E4+S8 paired spread with the same analysis, reported as an independent mechanism-linked comparison; it cannot override a failed primary. Report W/D/L, score rate, absolute spread and panel CI, full/fallback trials, cap hits, decision time, and total wall per arm.

Integrity gate: all 20 terminal games per arm, exact seed set, zero truncations/helper failures/illegal actions/>1200ms decisions, fixed configurations and all frozen hashes, total under 4h. Any failure prohibits all outcome comparisons and retires the block.

## Interpretation and advancement

If the primary interval crosses zero, classify the playing-strength result as inconclusive. If its upper bound is below zero, classify the package as harmful at this budget. A positive result supports only the adaptive package on this equal-clock opponent setup; it does not alter production defaults or clear rung 13. Any promotion attempt requires a separate exact EX-182 confirm, mean spread >=+8 and 95% CI lower >0.

## Reproduction

Commands, environment, source/binary hashes, analysis program, and integrity requirements are in `M-594_implementation_freeze.json`.
