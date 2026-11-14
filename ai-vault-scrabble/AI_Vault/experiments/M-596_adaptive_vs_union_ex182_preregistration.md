# M596 preregistration: adaptive E4+S8 relative comparison on EX-182

**Date:** 2026-11-14. **Class:** independent paired relative-strength confirmation for champion-adoption review. No default change is authorized by this experiment.

## Rationale and hypothesis

M595 established that adaptive E4+S8 passes the absolute EX-182 rung-13 significant-win gate. Its current `equity_score_union` control also passed and scored 26.85 points higher on the same 20 paired seeds, but that comparison was preregistered as descriptive and has no inferential interval. M596 tests whether adaptive E4+S8 improves spread relative to the current union under identical official court settings on a fresh cohort.

**Hypothesis:** adaptive candidate-aware root allocation improves paired spread over `equity_score_union` by a practically meaningful amount under EX-182.

## Frozen design

Run 20 games per arm on fresh paired NWL23 seeds **20270253?20270272** against pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread and 24-second helper timeout. Control is `equity_score_union`; treatment is `equity4_score8_budget96`. Use exact EX-182 settings in both arms: Rust depth 2, 1200ms rollout cap, 12 configured candidates, eight base requested trials, max-score inner reply, legacy rollout utility/transition, uniform rack model/allocation, spread objective, exact endgame threshold 6, existing score-sacrifice guard. No total-decision limit, reserve, cooperative-movegen override, or other policy difference. Run arms sequentially and preserve raw outputs.

Require both arms to complete all 20 terminal games on the exact same seed set with no truncations, helper failures, illegal actions, court mismatch, or frozen-hash failures; combined wall cap 4 hours; no retries/replacements. Do not analyze outcomes unless integrity passes.

## Primary analysis and decision rule

For each seed, compute `d = treatment spread - control spread`. The sole primary is the paired mean of `d`, with the two-sided 95% paired t interval (df=19). The relative-strength hypothesis is supported for adoption review only if the mean is at least **+8 spread points** and the interval lower endpoint is **>0**. A CI upper endpoint below zero is evidence against the candidate; all other outcomes are inconclusive. Report every paired difference, arm W/D/L and absolute intervals, compute, and timing. Do not pool with M595 or use its outcomes to tune this test.

This is a comparison/adoption-evidence gate, not a new rung criterion. Even a pass triggers documented adoption review; it does not automatically alter champion defaults. A failed or inconclusive result leaves the production champion/default unchanged.

## Reproduction

Use the frozen commands and file hashes in `M-596_implementation_freeze.json`; run the analyzer only after both panels and integrity checks pass.
