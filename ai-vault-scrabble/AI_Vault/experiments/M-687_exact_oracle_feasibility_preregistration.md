# M687: exact-oracle feasibility on the frozen M686 roots

**Date:** 2026-11-16  
**Type:** Exact-reference feasibility only; no MCTS outputs or strength claim.  
**Primary family:** Runtime, correctness, and measurement infrastructure.  
**Status:** Preregistered before action-support freeze or exact-oracle execution.

## Motivation

M686 produced ten public roots in each split under a bounded first-eligible quota sampler. The next unresolved risk is whether the physical-index two-root-decision reference can complete on those positions within the frozen M683 budget. This must be answered before any MCTS comparison.

## Frozen inputs and procedure

- Use the first ten M686 public roots per split in the order already frozen by ascending source seed. Freeze the top four first-root moves by M683 static equity ordering; second-root exact search uses full legal support plus pass, as in M683.
- Run development first. For each root, compute exact physical-index value for all four first-root actions with one shared `SearchBudget`: 250,000 expansions, 60 seconds, 2 GiB RSS. The parent enforces the 60-second deadline and kills the entire worker process tree. Persist only completion status, expansions, elapsed time, and cleanup status. The worker must discard exact values and chosen actions.
- A root passes only if all four values complete within the shared cap and the worker exits cleanly. Continue to heldout only if at least 8/10 development roots pass, with no integrity error or failed cleanup. Otherwise stop and leave heldout exact feasibility unopened.
- Heldout feasibility uses the same procedure and requires at least 8/10 complete roots. No selection or replacement based on runtime; all ten frozen roots are attempted once.
- Exact scores and action rankings are not persisted or printed. This feasibility study does not compare public-observation MCTS to the per-determinization control.

## Limits and follow-up

Passing means the exact reference is computationally available for a later preregistered algorithm-value study on this frozen cohort. It does not show that MCTS improves decisions. A later study must freeze the experiment source, recompute exact values under its own registered gate, preserve development/heldout separation, and follow the existing M683 criteria or preregister a justified new design before any value is observed.

M683's 6830201-6830240 roots remain retired and excluded. M686's cohort was obtained without hidden rack or bag-order persistence; no Macondo seeds or labels are used.
