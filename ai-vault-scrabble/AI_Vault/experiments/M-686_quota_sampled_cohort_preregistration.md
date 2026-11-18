# M686: bounded quota sampling of eligible public roots

**Date:** 2026-11-16  
**Type:** Cohort construction protocol; no decision mechanism or strength claim.  
**Primary family:** Data generation infrastructure.  
**Status:** Preregistered before implementation freeze and seed reservation.

## Motivation

M683 found 2 eligible roots in 40 ordinary games. M684's 40-game arms found 8/40 ordinary and 7/40 state-directed roots. M685's unchanged state-directed generator produced 8/100 development and 17/100 heldout, missing its fixed 10-per-split floor. The evidence points to a sparse, seed-variable eligibility event. M686 tests a bounded, outcome-blind quota-sampling protocol instead of a fixed small source-game count.

## Frozen procedure

- Use the exact unchanged M684 state-directed policy and M683 public eligibility: seven-tile acting rack, bag 1-3, opponent rack nonempty, 4-40 legal root plays.
- Development seed frame: 6860001-6860250. Heldout frame: 6861001-6861250. Development collection runs first; heldout collection starts only after ten development roots are frozen.
- Within each frame, consume seeds in ascending order and retain the first ten eligible roots. Stop that split immediately at ten. Maximum 250 games per split. This stopping rule depends only on the public eligibility predicate, before action support or any algorithm value is computed.
- One first eligible root/game. Complete each source game within 120 plies and assert tile conservation. Persist public observations only; never serialize hidden opponent rack or ordered bag.
- If a split does not reach ten within its frame, mark M686 infeasible and do not extend or replace the seed frame. Retire the full reserved blocks, including unused seeds.
- After both cohorts are frozen, a separate preregistered experiment may test exact-oracle feasibility on the frozen roots. M686 itself computes no action rankings, exact values, MCTS outputs, or policy regret.

## Success and limits

Success means ten eligible public roots were obtained in both splits within the fixed maximum. It establishes only that this bounded sampling protocol can form a cohort. It does not imply representative population prevalence, exact-oracle feasibility, algorithm improvement, or competitive strength. The M683/M684/M685 roots are context only and are not pooled or reused.
