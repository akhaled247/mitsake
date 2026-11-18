# M684: state-directed public-root cohort feasibility

**Date:** 2026-11-16  
**Primary family:** Data and opponent characterization (infrastructure-only; no decision mechanism tested).  
**Status:** Preregistered before implementation, freeze, or seed use.  
**Purpose:** Determine whether a legal public-state generation policy can supply enough low-bag roots for a later independent algorithm experiment. No result from this study is a strength or move-quality claim.

## Hypothesis and mechanism

M683's ordinary RandomAgent self-play produced 2 eligible roots in 40 games, one per split, where 10 per 20-game split were required. Hypothesis: the main scarcity is premature rack-out when the bag is empty. A public rack-preserving policy that, at bag count <=3, avoids plays predicted to leave the acting rack empty after the available refill will keep games alive long enough to capture eligible public roots.

The policy uses only the acting player's rack, public bag count, board, and legal plays. It chooses uniformly from legal plays that leave at least one tile after available refill; if none exist it passes. At bag count >3, both seats use the existing seeded RandomAgent. The control is ordinary seeded RandomAgent-vs-RandomAgent self-play. This is a data-generation intervention; it will not compare MCTS or score playing strength.

## Frozen procedure

- Fresh NWL23 local source games, maximum 120 plies each.
- Control block: seeds 6840201-6840240. Development 6840201-6840220; heldout 6840221-6840240.
- State-directed block: seeds 6840241-6840280. Development 6840241-6840260; heldout 6840261-6840280.
- Use each seed exactly once; one first eligible root/game. No replacement or retry.
- Eligibility is M683's public criterion: acting rack of 7, bag count 1-3, opponent rack nonempty, and 4-40 legal plays. Persist board, acting rack, public unseen multiset, score/history, and counts only. Never serialize opponent rack or ordered bag.
- Primary outcome: eligible-game count per generator and split. Secondary diagnostics: bag count, legal-play count, game terminal reason and length. No values, selected MCTS actions, or policy regrets are calculated.
- Feasibility criterion for a later generator: state-directed arm reaches at least 10 eligible games in each 20-seed split, with complete source games and tile invariants. This does not open any M683 data or authorize M683 reruns. A later MCTS experiment requires its own preregistration, fresh seeds, and source freeze.
- If any source game is incomplete or tile integrity fails, classify the affected generator feasibility run as invalid and retain all artifacts. Do not replace seeds.

## Falsification and limits

If the directed arm does not reach 10 eligible roots in each split, this rack-preservation intervention is insufficient. A successful eligibility rate supports only the cohort-generation mechanism; it says nothing about public-observation MCTS, competitive playing strength, or transfer to Macondo. The M683 block and its two roots remain retired and excluded.

## Provenance

The M683 ordinary cohort is context only (2/40 eligible); its states and seeds are not pooled into M684. No external source data, Macondo seed, hidden rack label, or heldout algorithm outcome is used.
